from django.utils.translation import gettext_lazy as _


class CheckPointTypes:
    AIR = 'AIR'
    JD = 'JD'
    RIV = 'RIV'
    AVT = 'AVT'

    CHOICES = [
        (AIR, 'Airport'),
        (JD, 'Railway'),
        (RIV, 'River'),
        (AVT, 'Road'),
    ]


class BorderCheckPointStatus:
    ACTIVE = "active"
    INACTIVE = "inactive"
    UNDER_CONSTRUCTION = "under_construction"

    CHOICES = [
        (ACTIVE, "Active"),
        (INACTIVE, "Inactive"),
        (UNDER_CONSTRUCTION, "Under Construction"),
    ]


class CheckpointUserStatus:
    ACTIVE = 'active'
    INACTIVE = 'inactive'

    CHOICES = [
        (ACTIVE, _('Active')),
        (INACTIVE, _('Inactive')),
    ]


class UserTypes:
    SUPERADMIN = "superadmin"
    REGION_ADMIN = "region_admin"
    CHECKPOINT_ADMIN = "checkpoint_admin"
    CHECKPOINT_USER = "checkpoint_user"

    CHOICES = [
        (SUPERADMIN, "Superadmin"),
        (REGION_ADMIN, "Region Admin"),
        (CHECKPOINT_ADMIN, "Checkpoint Admin"),
        (CHECKPOINT_USER, "Checkpoint User"),
    ]

    DEFAULT = SUPERADMIN


class DocumentTypes:
    """Document type codes"""
    IGDC = 'IGDC'  # Иностранный документ
    P = 'P'  # Паспорт
    PD = 'PD'  # Дип. паспорт
    PT = 'PT'  # Документ ЛБГ
    RETS = 'RETS'  # Сертификат возвращения
    LRET = 'LRET'  # Сертификат возвращения ЛБГ
    LPT = 'LPT'  # Документ ЛБГ
    IU = 'IU'  # ID-карта

    CHOICES = [
        (IGDC, 'Иностранный документ'),
        (P, 'Паспорт'),
        (PD, 'Дип. паспорт'),
        (PT, 'Документ ЛБГ'),
        (RETS, 'Сертификат возвращения'),
        (LRET, 'Сертификат возвращения ЛБГ'),
        (LPT, 'Документ ЛБГ'),
        (IU, 'ID-карта'),
    ]


class VisaEntryTypes:
    SINGLE_ENTRY = 'single_entry'
    MULTIPLE_ENTRY = 'multiple_entry'
    TRANSIT = 'transit'

    CHOICES = [
        (SINGLE_ENTRY, 'Single Entry'),
        (MULTIPLE_ENTRY, 'Multiple Entry'),
        (TRANSIT, 'Transit'),
    ]

class ViolationTypes:
    """Violation type constants"""
    EXPIRED_DOCUMENT = 'expired_document'
    INVALID_VISA = 'invalid_visa'
    PROHIBITED_ITEMS = 'prohibited_items'
    FALSE_DECLARATION = 'false_declaration'
    OVERSTAY = 'overstay'
    DOCUMENT_FRAUD = 'document_fraud'
    IDENTITY_MISMATCH = 'identity_mismatch'

    CHOICES = [
        (EXPIRED_DOCUMENT, 'Expired Document'),
        (INVALID_VISA, 'Invalid Visa'),
        (PROHIBITED_ITEMS, 'Prohibited Items'),
        (FALSE_DECLARATION, 'False Declaration'),
        (OVERSTAY, 'Overstay'),
        (DOCUMENT_FRAUD, 'Document Fraud'),
        (IDENTITY_MISMATCH, 'Identity Mismatch'),
    ]


class CrossingStatuses:
    """Border crossing status constants"""
    PENDING = 'pending'
    APPROVED = 'approved'
    DENIED = 'denied'
    UNDER_REVIEW = 'under_review'
    CANCELLED = 'cancelled'

    CHOICES = [
        (PENDING, 'Pending'),
        (APPROVED, 'Approved'),
        (DENIED, 'Denied'),
        (UNDER_REVIEW, 'Under Review'),
        (CANCELLED, 'Cancelled'),
    ]

class BorderCrossingPhotoTypes:
    PASSPORT = 'passport' # photo in the passport
    PASSPORT_SCAN = 'passport_scan' # scan of passport
    CAMERA = 'camera' # photo from camera
    GCP = 'gcp' # photo from gcp
    CHIP = 'chip'

    CHOICES = [
        (PASSPORT, 'Passport'),
        (CAMERA, 'Camera'),
        (GCP, 'GCP'),
        (CHIP, 'Chip'),
        (PASSPORT_SCAN, 'Passport Scan')
    ]


class BaseDirections:
    ARRIVAL = 'arrival'
    DEPARTURE = 'departure'
    TRANSIT = 'transit'

    CHOICES = [
        (ARRIVAL, 'Arrival'),
        (DEPARTURE, 'Departure'),
        (TRANSIT, 'Transit'),
    ]

    LIST = [ARRIVAL, DEPARTURE, TRANSIT]


class TrainDirections(BaseDirections):
    pass


class FlightDirections(BaseDirections):
    pass


class VehicleDirections(BaseDirections):
    pass


class SeverityLevels:
    LOW = 'low'
    MEDIUM = 'medium'
    HIGH = 'high'
    CRITICAL = 'critical'

    CHOICES = [
        (LOW, 'Low'),
        (MEDIUM, 'Medium'),
        (HIGH, 'High'),
        (CRITICAL, 'Critical'),
    ]


class CrossingDirections:
    """Direction of border crossing"""
    ENTRY = 'entry'
    EXIT = 'exit'
    LIST = [EXIT, ENTRY]

    CHOICES = [
        (ENTRY, _('Entry')),
        (EXIT, _('Exit')),
    ]


class ValidationStatuses:
    """Status for various validation checks"""
    PENDING = 'pending'
    SUCCESS = 'success'
    FAILED = 'failed'
    ERROR = 'error'
    NOT_REQUIRED = 'not_required'

    CHOICES = [
        (PENDING, _('Pending')),
        (SUCCESS, _('Success')),
        (FAILED, _('Failed')),
        (ERROR, _('Error')),
        (NOT_REQUIRED, _('Not Required')),
    ]


class BlacklistReasons:
    """Reasons for blacklisting individuals"""
    SECURITY_THREAT = 'security_threat'
    CRIMINAL_RECORD = 'criminal_record'
    IMMIGRATION_VIOLATION = 'immigration_violation'
    DOCUMENT_FRAUD = 'document_fraud'
    OVERSTAY = 'overstay'
    DEPORTATION = 'deportation'
    SUSPICIOUS_ACTIVITY = 'suspicious_activity'
    COURT_ORDER = 'court_order'
    ADMINISTRATIVE = 'administrative'
    OTHER = 'other'

    CHOICES = [
        (SECURITY_THREAT, _('Security Threat')),
        (CRIMINAL_RECORD, _('Criminal Record')),
        (IMMIGRATION_VIOLATION, _('Immigration Violation')),
        (DOCUMENT_FRAUD, _('Document Fraud')),
        (OVERSTAY, _('Overstay')),
        (DEPORTATION, _('Deportation')),
        (SUSPICIOUS_ACTIVITY, _('Suspicious Activity')),
        (COURT_ORDER, _('Court Order')),
        (ADMINISTRATIVE, _('Administrative')),
        (OTHER, _('Other')),
    ]


class RiskLevels:
    LOW = 'low'
    MEDIUM = 'medium'
    HIGH = 'high'
    CRITICAL = 'critical'

    CHOICES = [
        (LOW, _('Low')),
        (MEDIUM, _('Medium')),
        (HIGH, _('High')),
        (CRITICAL, _('Critical')),
    ]
    DEFAULT = LOW


class GenderTypes:
    MALE = 'M'
    FEMALE = 'F'
    UNKNOWN = 'N'

    CHOICES = [
        (MALE, _('Male')),
        (FEMALE, _('Female')),
        (UNKNOWN, _('Unknown/Other')),
    ]


class FileCategories:
    """File type choices"""
    PASSPORT_IMAGE = 'passport_image'
    DOCUMENT = 'document'
    PRIVATE = 'private'
    MEDIA = 'media'
    STATIC = 'static'

    CHOICES = [
        (PASSPORT_IMAGE, _('Passport Image')),
        (DOCUMENT, _('Document')),
        (PRIVATE, _('Private File')),
        (MEDIA, _('Media File')),
        (STATIC, _('Static File')),
    ]


class FileTypes:
    IMAGE = 'image'
    VIDEO = 'video'
    AUDIO = 'audio'
    DOCUMENT = 'document'
    OTHER = 'other'

    CHOICES = [
        (IMAGE, _('Image')),
        (VIDEO, _('Video')),
        (AUDIO, _('Audio')),
        (DOCUMENT, _('Document')),
        (OTHER, _('Other')),
    ]

    IMAGE_EXTENSIONS = ['jpg', 'jpeg', 'png', 'bmp']
    DOCUMENT_EXTENSIONS = ['pdf', 'doc', 'docx', 'txt', 'xls', 'xlsx', 'csv']

    ALLOWED_EXTENSIONS = IMAGE_EXTENSIONS + DOCUMENT_EXTENSIONS

    IMAGE_CONTENT_TYPES = [
        'image/jpeg',
        'image/jpg',
        'image/png',
        'image/bmp', # regula image format
    ]

    DOCUMENT_CONTENT_TYPES = [
        # PDF
        'application/pdf',
        # Word
        'application/msword',
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        # Excel
        'application/vnd.ms-excel',
        'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        # Text
        'text/plain',
        'text/csv',
    ]


class AccessLevels:
    PUBLIC = 'public'
    PRIVATE = 'private'
    RESTRICTED = 'restricted'
    CONFIDENTIAL = 'confidential'
    SECRET = 'secret'
    TOP_SECRET = 'top_secret'

    CHOICES = [
        (PUBLIC, _('Public')),
        (PRIVATE, _('Private')),
        (RESTRICTED, _('Restricted')),
        (CONFIDENTIAL, _('Confidential')),
        (SECRET, _('Secret')),
        (TOP_SECRET, _('Top Secret')),
    ]


class FileStatus:
    ACTIVE = 'active'
    ARCHIVED = 'archived'
    DELETED = 'deleted'

    CHOICES = [
        (ACTIVE, _('Active')),
        (ARCHIVED, _('Archived')),
        (DELETED, _('Deleted')),
    ]


class AccessType:
    READ = 'read'
    DELETE = 'delete'
    UPDATE = 'update'
    DOWNLOAD = 'download'

    CHOICES = [
        (READ, _('Read')),
        (DELETE, _('Delete')),
        (DOWNLOAD, _('Download')),
        (UPDATE, _('Update')),
    ]


class FileProcessingStatus:
    PENDING = 'pending'
    PROCESSING = 'processing'
    COMPLETED = 'completed'
    FAILED = 'failed'

    CHOICES = [
        (PENDING, _('Pending')),
        (PROCESSING, _('Processing')),
        (COMPLETED, _('Completed')),
        (FAILED, _('Failed')),
    ]

    DEFAULT = COMPLETED