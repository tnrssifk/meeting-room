class BookingError(Exception):
    

    def __init__(self, code, status_code):
        self.code = code
        self.status_code = status_code
        super().__init__(code)


class BookingService:
    def __init__(self, rooms):
        self.rooms = set(rooms)
        self.bookings = {}
        self.used_ids = set()

    def book(self, booking_id, room, start, end):
        
        if booking_id in self.used_ids:
            raise BookingError("duplicate_id", 409)

        
        if room not in self.rooms:
            raise BookingError("unknown_room", 404)

        
        if not (0 <= start < end <= 24):
            raise BookingError("invalid_interval", 422)

        
        for booking in self.bookings.values():
            if (
                booking["room"] == room
                and start < booking["end"]
                and booking["start"] < end
            ):
                raise BookingError("overlap", 409)

        
        self.bookings[booking_id] = {"room": room, "start": start, "end": end}

        self.used_ids.add(booking_id)

        return {"id": booking_id}

    def cancel(self, booking_id):
        if booking_id not in self.bookings:
            raise BookingError("not_active", 404)

        del self.bookings[booking_id]

    def get_state(self):
        return {"active_ids": sorted(self.bookings.keys())}
