from rest_framework import serializers

from .models import Event, Registration


class EventSerializer(serializers.ModelSerializer):
    organizer = serializers.ReadOnlyField(source="organizer.username")
    seats_left = serializers.ReadOnlyField()

    class Meta:
        model = Event
        fields = ["id", "title", "description", "location", "starts_at", "capacity", "seats_left", "organizer", "created_at"]


class RegistrationSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source="user.username")

    class Meta:
        model = Registration
        fields = ["id", "event", "user", "created_at"]
