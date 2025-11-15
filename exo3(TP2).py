from dataclasses import dataclass, field
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from uuid import uuid4


# ------------------------------------------------------
# 📌 Exceptions personnalisées
# ------------------------------------------------------

class ReservationConflictError(Exception):
    def __init__(self, message="Conflit entre réservations."):
        super().__init__(message)

class PriceCalculationError(Exception):
    def __init__(self, message="Erreur dans le calcul du prix."):
        super().__init__(message)

class InvalidTimezoneError(Exception):
    def __init__(self, message="Fuseau horaire invalide."):
        super().__init__(message)

class CancellationNotAllowed(Exception):
    def __init__(self, message="Cette réservation ne peut pas être annulée."):
        super().__init__(message)


# ------------------------------------------------------
# 📌 Classe Room
# ------------------------------------------------------

@dataclass
class Room:
    name: str
    base_price: float
    capacity: int
    timezone: str

    def __post_init__(self):
        try:
            self.tz = ZoneInfo(self.timezone)
        except ZoneInfoNotFoundError:
            raise InvalidTimezoneError(f"Fuseau horaire invalide : {self.timezone}")


# ------------------------------------------------------
# 📌 Classe Reservation
# ------------------------------------------------------

@dataclass
class Reservation:
    room: Room
    start: datetime
    end: datetime
    client: str
    special_conditions: list = field(default_factory=list)

    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: datetime = field(default_factory=datetime.utcnow)
    final_price: float = 0.0

    def __post_init__(self):
        if self.start >= self.end:
            raise ValueError("start < end obligatoire.")

        # Appliquer tzinfo de la salle si non fourni
        if self.start.tzinfo is None:
            self.start = self.start.replace(tzinfo=self.room.tz)
        if self.end.tzinfo is None:
            self.end = self.end.replace(tzinfo=self.room.tz)

    def start_utc(self):
        return self.start.astimezone(ZoneInfo("UTC"))

    def end_utc(self):
        return self.end.astimezone(ZoneInfo("UTC"))

    def duration_hours(self):
        return (self.end - self.start).total_seconds() / 3600


# ------------------------------------------------------
# 📌 Classe BookingSystem
# ------------------------------------------------------

class BookingSystem:
    def __init__(self):
        self.rooms = {}
        self.reservations = {}

    # --------------------------------------------------
    # 1️⃣ add_room
    # --------------------------------------------------
    def add_room(self, room: Room):
        self.rooms[room.name] = room

    # --------------------------------------------------
    # 2️⃣ make_reservation
    # --------------------------------------------------
    def make_reservation(self, room_name, start, end, client, special_conditions=None):

        if special_conditions is None:
            special_conditions = []

        if room_name not in self.rooms:
            raise InvalidTimezoneError(f"Salle introuvable : {room_name}")

        room = self.rooms[room_name]

        # Créer l'objet Reservation
        reservation = Reservation(room, start, end, client, special_conditions)

        # Vérifier les conflits (en UTC)
        for r in self.reservations.values():
            if r.room.name != room_name:
                continue

            if not (reservation.end_utc() <= r.start_utc() or reservation.start_utc() >= r.end_utc()):
                raise ReservationConflictError(
                    f"Conflit avec la réservation {r.id}."
                )

        # Calcul du prix final
        reservation.final_price = self.calculate_price(room, reservation)

        # Sauvegarde
        self.reservations[reservation.id] = reservation
        return reservation

    # --------------------------------------------------
    # 3️⃣ cancel_reservation
    # --------------------------------------------------
    def cancel_reservation(self, reservation_id):

        if reservation_id not in self.reservations:
            return
        
        reservation = self.reservations[reservation_id]

        if "non-refundable" in reservation.special_conditions:
            raise CancellationNotAllowed(
                "Cette réservation est non-remboursable et ne peut être annulée."
            )

        del self.reservations[reservation_id]

    # --------------------------------------------------
    # 4️⃣ calculate_price
    # --------------------------------------------------
    def calculate_price(self, room: Room, reservation: Reservation):
        try:
            base = room.base_price * reservation.duration_hours()
        except Exception as e:
            raise PriceCalculationError(f"Erreur lors du calcul : {e}")

        price = base

        # ----- Weekend (+20%) -----
        local_start = reservation.start.astimezone(room.tz)
        if local_start.weekday() >= 5:  # 5=samedi, 6=dimanche
            price *= 1.20

        # ----- Last minute (+50%) -----
        if reservation.created_at >= (reservation.start_utc() - timedelta(hours=48)):
            if "non-refundable" not in reservation.special_conditions:  
                price *= 1.50

        # ----- Early bird (-10%) -----
        if reservation.created_at <= (reservation.start_utc() - timedelta(days=30)):
            price *= 0.90

        # Convert currency (hook extensible)
        price = self._convert_currency(price)

        return round(price, 2)

    # Méthode extensible
    def _convert_currency(self, amount, currency="EUR"):
        return amount

    # --------------------------------------------------
    # 5️⃣ revenue_report
    # --------------------------------------------------
    def revenue_report(self, start_date, end_date):

        start_utc = start_date.astimezone(ZoneInfo("UTC"))
        end_utc = end_date.astimezone(ZoneInfo("UTC"))

        total_revenue = 0
        count = 0
        by_room = {}

        for r in self.reservations.values():

            if r.end_utc() >= start_utc and r.start_utc() <= end_utc:
                count += 1
                total_revenue += r.final_price

                by_room.setdefault(r.room.name, 0)
                by_room[r.room.name] += r.final_price

        return {
            "total_reservations": count,
            "total_revenue": round(total_revenue, 2),
            "by_room": by_room
        }
