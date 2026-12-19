from django.db import IntegrityError
from django.db.models import Q
from django.http import JsonResponse
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Event
from .serializers import EventSerializer, RegistrationSerializer


class IsOrganizerOrReadOnly(permissions.BasePermission):
    """Anyone can read; only the organizer can change or delete an event."""

    def has_object_permission(self, request, view, obj):
        return request.method in permissions.SAFE_METHODS or obj.organizer == request.user


class EventViewSet(viewsets.ModelViewSet):
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOrganizerOrReadOnly]

    def get_queryset(self):
        qs = Event.objects.select_related("organizer").prefetch_related("registrations")
        search = self.request.query_params.get("search")
        if search:
            qs = qs.filter(Q(title__icontains=search) | Q(location__icontains=search))
        return qs

    def perform_create(self, serializer):
        serializer.save(organizer=self.request.user)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def register(self, request, pk=None):
        event = self.get_object()
        if event.seats_left <= 0:
            return Response({"detail": "Event is full."}, status=status.HTTP_409_CONFLICT)
        try:
            registration = event.registrations.create(user=request.user)
        except IntegrityError:
            return Response({"detail": "Already registered."}, status=status.HTTP_409_CONFLICT)
        return Response(RegistrationSerializer(registration).data, status=status.HTTP_201_CREATED)


def health(request):
    """Used by Docker, Nginx and monitoring to check that the app is alive."""
    return JsonResponse({"status": "ok"})
