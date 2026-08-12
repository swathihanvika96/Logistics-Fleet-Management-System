from enum import Enum


class UserRole(str, Enum):
    ADMIN = "Admin"
    FLEET_MANAGER = "Fleet Manager"
    DRIVER = "Driver"


class VehicleStatus(str, Enum):
    AVAILABLE = "Available"
    ASSIGNED = "Assigned"
    MAINTENANCE = "Maintenance"
    INACTIVE = "Inactive"


class DriverStatus(str, Enum):
    ACTIVE = "Active"
    INACTIVE = "Inactive"


class TripStatus(str, Enum):
    SCHEDULED = "Scheduled"
    STARTED = "Started"
    IN_TRANSIT = "In Transit"
    DELIVERED = "Delivered"
    CANCELLED = "Cancelled"


class MaintenanceStatus(str, Enum):
    SCHEDULED = "Scheduled"
    IN_PROGRESS = "In Progress"
    COMPLETED = "Completed"