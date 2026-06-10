from typing import Any


class BookingChannelAdapter:
    """Neutral adapter boundary for external reservation or distribution systems."""

    def fetch_reservation_snapshot(self, hotel_id: str, stay_date: str) -> dict[str, Any]:
        raise NotImplementedError("Connect this method to the selected booking platform API.")

    def publish_rate_recommendation(
        self,
        hotel_id: str,
        room_type: str,
        stay_date: str,
        recommended_rate: float,
    ) -> dict[str, Any]:
        raise NotImplementedError("Connect this method to the selected rate distribution API.")


class MockBookingChannelAdapter(BookingChannelAdapter):
    def fetch_reservation_snapshot(self, hotel_id: str, stay_date: str) -> dict[str, Any]:
        return {
            "hotel_id": hotel_id,
            "stay_date": stay_date,
            "room_type": "STANDARD",
            "current_bookings": 52,
            "room_capacity": 100,
            "base_rate": 125.0,
            "competitor_rate": 133.0,
            "event_score": 0.3,
        }

    def publish_rate_recommendation(
        self,
        hotel_id: str,
        room_type: str,
        stay_date: str,
        recommended_rate: float,
    ) -> dict[str, Any]:
        return {
            "status": "queued",
            "hotel_id": hotel_id,
            "room_type": room_type,
            "stay_date": stay_date,
            "recommended_rate": recommended_rate,
        }

