# MyID Service - Complete Integration Documentation

## Overview

This is a comprehensive Python/Django implementation of MyID services including:

1. **Box on Premise** - Liveness detection and face comparison (offline)
2. **Cloud API** - OAuth-based liveness and comparison (online)
3. **1:N Face Search** - Face database management and search

All implementations are based on official MyID documentation and follow SOLID principles.

---

## Features

### ✅ Box on Premise
- ✓ Liveness-only verification
- ✓ Comparison-only verification  
- ✓ Combined liveness + comparison
- ✓ Synchronous (immediate result) mode
- ✓ Asynchronous (task-based) mode
- ✓ Automatic polling with retry logic
- ✓ Photo caching via person_id
- ✓ Health check endpoint

### ✅ Cloud API
- ✓ OAuth 2.0 authentication
- ✓ Access token management
- ✓ Refresh token support
- ✓ All verification types
- ✓ Automatic token refresh on expiry
- ✓ Asynchronous verification with polling

### ✅ 1:N Face Search
- ✓ Add photo to database
- ✓ Update existing photo
- ✓ Delete photo
- ✓ Check if person exists
- ✓ Search with similarity threshold
- ✓ Group-based search
- ✓ Async search with polling

### ✅ General
- ✓ Comprehensive error handling
- ✓ Detailed logging
- ✓ Type hints throughout
- ✓ Dataclass-based responses
- ✓ Settings validation
- ✓ Base64 image formatting
- ✓ Connection timeout handling
- ✓ Retry mechanisms

---

## Installation

### Requirements

```bash
pip install requests django python-dotenv
```

### Project Structure

```
src/apps/integrations/myid/
├── __init__.py
├── myid_service_complete.py    # Main service implementation
├── exceptions.py                # Custom exceptions
├── dataclasses.py              # Response models
└── README.md                   # This file
```

---

## Quick Start

### 1. Configure Settings

Add to your `settings.py`:

```python
# MyID Box on Premise
MYID_BOX_BASE_URL = os.getenv('MYID_BOX_BASE_URL', 'http://myid-box.local')

# MyID Cloud
MYID_CLOUD_BASE_URL = os.getenv('MYID_CLOUD_BASE_URL', 'https://myid-cloud.example.com')
MYID_CLOUD_USERNAME = os.getenv('MYID_CLOUD_USERNAME')
MYID_CLOUD_PASSWORD = os.getenv('MYID_CLOUD_PASSWORD')

# MyID Face Search
MYID_BASE_URL = os.getenv('MYID_BASE_URL', 'http://myid-api.local')
```

### 2. Environment Variables

Create `.env.development`:

```bash
# Box on Premise
MYID_BOX_BASE_URL=http://192.168.1.100:8000

# Cloud API
MYID_CLOUD_BASE_URL=https://myid-cloud.uzinfocom.uz
MYID_CLOUD_USERNAME=airport_user
MYID_CLOUD_PASSWORD=your_secure_password

# Face Search
MYID_BASE_URL=http://192.168.1.101:9000
```

### 3. Basic Usage

```python
from myid_service_complete import (
    MyIDBoxService,
    RequestType,
    VerificationSettings
)

# Initialize service
service = MyIDBoxService()

# Configure settings
settings = VerificationSettings(
    head_rotation=True,
    blink_threshold=0.5,
    comparison_threshold=0.7,
    single_face_only=True
)

# Verify liveness + comparison
result = service.verify_with_polling(
    request_type=RequestType.LIVENESS_COMPARISON,
    camera_image="base64_camera_photo...",
    external_id=12345,
    id_image="base64_passport_photo...",
    settings_obj=settings
)

if result.is_alive and result.is_recognized:
    print("✓ Verification successful")
else:
    print("✗ Verification failed")
```

---

## API Reference

### Box on Premise Service

#### Synchronous Verification

```python
def verify_sync(
    request_type: RequestType,        # LIVENESS_ONLY, COMPARISON_ONLY, LIVENESS_COMPARISON
    camera_image: str,                # Base64 encoded camera photo
    external_id: int,                 # Unique request ID
    person_id: Optional[str] = None,  # For caching passport photo
    id_image: Optional[str] = None,   # Base64 passport photo
    face_data: Optional[str] = None,  # 3D face mask
    settings_obj: Optional[VerificationSettings] = None
) -> VerificationResult
```

**Example:**

```python
result = service.verify_sync(
    request_type=RequestType.LIVENESS_ONLY,
    camera_image=camera_base64,
    external_id=123
)
print(f"Is alive: {result.is_alive}")
```

#### Asynchronous Verification

```python
# Start verification
task_id = service.verify_async(
    request_type=RequestType.COMPARISON_ONLY,
    camera_image=camera_base64,
    external_id=456,
    id_image=passport_base64
)

# Poll for result
result = service.get_verification_result(task_id, wait=3.0)
```

#### Automatic Polling

```python
result = service.verify_with_polling(
    request_type=RequestType.LIVENESS_COMPARISON,
    camera_image=camera_base64,
    external_id=789,
    id_image=passport_base64,
    max_retries=10,
    poll_interval=2.0
)
```

#### Health Check

```python
health = service.healthcheck()
if health['state'] == 'Ok':
    print("✓ Service healthy")
```

### Cloud Service

#### Authentication

```python
from myid_service_complete import MyIDCloudService

service = MyIDCloudService(
    username="your_username",
    password="your_password"
)

# Get tokens
tokens = service.authenticate()
print(f"Access token: {tokens.access_token}")
print(f"Refresh token: {tokens.refresh_token}")

# Refresh when needed
new_token = service.refresh_access_token()
```

#### Verification

```python
# Verify with automatic polling and token refresh
result = service.verify_with_polling(
    request_type=RequestType.LIVENESS_COMPARISON,
    camera_image=camera_base64,
    external_id=999,
    person_id="AA1234567",
    id_image=passport_base64,
    settings_obj=settings
)
```

### Face Search Service

#### Add Photo

```python
from myid_service_complete import MyIDFaceSearchService

service = MyIDFaceSearchService()

service.add_photo(
    person_id="AA1234567",
    image_base64=passport_base64,
    group_id=1  # Optional: organize by checkpoint
)
```

#### Search Photo

```python
# Search with automatic polling
results = service.search_with_retry(
    camera_photo_base64=camera_base64,
    probability=70,  # 70% similarity threshold
    k=5,            # Top 5 matches
    group_id=1
)

for match in results.results:
    print(f"Person: {match.person_id}")
    print(f"Similarity: {match.recognition_value * 100:.1f}%")
```

#### Update/Delete Photo

```python
# Update existing photo
service.update_photo("AA1234567", new_photo_base64)

# Delete photo
service.delete_photo("AA1234567")

# Check if exists
if service.exists("AA1234567"):
    print("Person found in database")
```

---

## Configuration

### Verification Settings

```python
from myid_service_complete import VerificationSettings

settings = VerificationSettings(
    # Liveness checks
    head_rotation=True,              # Check head rotation (-10 to +10 degrees)
    blink_threshold=0.5,             # Eye closure threshold (0.5-1.0 or -1)
    need_blurriness=True,            # Check photo blurriness
    color_image_only=True,           # Reject grayscale images
    single_face_only=True,           # Reject multiple faces
    
    # Comparison checks
    comparison_threshold=0.7,        # Similarity threshold (0.5-1.0)
    
    # Artifact detection
    artifact_detection=True,         # Detect glare and artifacts
    artifact_detection_lite=False,   # Detect foreign devices
    edge_detection=False             # Detect device frames
)
```

### Thresholds Guide

| Setting | Range | Recommended | Purpose |
|---------|-------|-------------|---------|
| `blink_threshold` | 0.5-1.0 or -1 | 0.5 | Eye closure detection |
| `comparison_threshold` | 0.5-1.0 | 0.7 | Face similarity |
| `probability` (search) | 40-90 | 70 | Search similarity |

**Higher threshold = stricter matching**

---

## Border Crossing Integration

### Complete Workflow Example

```python
def process_border_crossing(
    passport_number: str,
    passport_photo_base64: str,
    camera_photo_base64: str,
    crossing_id: int
) -> bool:
    """
    Complete border crossing verification
    
    Steps:
    1. Verify liveness (is person real?)
    2. Compare with passport (is this the passport owner?)
    3. Check blacklist (1:N search)
    """
    box_service = MyIDBoxService()
    search_service = MyIDFaceSearchService()
    
    # Step 1 & 2: Liveness + Comparison
    settings = VerificationSettings(
        head_rotation=True,
        blink_threshold=0.5,
        need_blurriness=True,
        comparison_threshold=0.7,
        artifact_detection=True
    )
    
    try:
        verification = box_service.verify_with_polling(
            request_type=RequestType.LIVENESS_COMPARISON,
            camera_image=camera_photo_base64,
            external_id=crossing_id,
            person_id=passport_number,
            id_image=passport_photo_base64,
            settings_obj=settings
        )
        
        # Check verification
        if not verification.is_alive:
            logger.warning(f"Liveness failed for {passport_number}")
            return False
            
        if not verification.is_recognized:
            logger.warning(f"Face mismatch for {passport_number}")
            return False
        
        # Step 3: Check blacklist
        blacklist_results = search_service.search_with_retry(
            camera_photo_base64=camera_photo_base64,
            probability=80,  # High threshold for blacklist
            k=1,
            group_id=999  # Blacklist group
        )
        
        if blacklist_results.results:
            best_match = blacklist_results.results[0]
            if best_match.recognition_value >= 0.8:
                logger.error(f"Blacklisted: {best_match.person_id}")
                return False
        
        # All checks passed
        logger.info(f"Border crossing approved for {passport_number}")
        return True
        
    except MyIDException as e:
        logger.error(f"Verification error: {e.message}")
        return False
```

### Django View Integration

```python
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

class BorderCrossingVerificationView(APIView):
    """API endpoint for border crossing verification"""
    
    def post(self, request):
        # Extract data
        passport_number = request.data.get('passport_number')
        passport_photo = request.data.get('passport_photo')  # base64
        camera_photo = request.data.get('camera_photo')      # base64
        crossing_id = request.data.get('crossing_id')
        
        # Validate inputs
        if not all([passport_number, passport_photo, camera_photo, crossing_id]):
            return Response(
                {'error': 'Missing required fields'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Process verification
        try:
            approved = process_border_crossing(
                passport_number=passport_number,
                passport_photo_base64=passport_photo,
                camera_photo_base64=camera_photo,
                crossing_id=crossing_id
            )
            
            if approved:
                return Response({
                    'status': 'approved',
                    'message': 'Border crossing approved',
                    'crossing_id': crossing_id
                })
            else:
                return Response({
                    'status': 'denied',
                    'message': 'Verification failed',
                    'crossing_id': crossing_id
                }, status=status.HTTP_403_FORBIDDEN)
                
        except MyIDException as e:
            return Response({
                'status': 'error',
                'message': str(e.message),
                'code': e.code
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
```

---

## Error Handling

### Error Codes

Based on MyID documentation state codes:

| Code | Message | Description |
|------|---------|-------------|
| 0 | In process | Task still processing |
| 1 | OK | Success |
| 2 | Image parse server error | Image processing failed |
| 3 | Image parse connection error | Cannot connect to image service |
| 4 | MyId server error | MyID backend error |
| 5 | MyId connection error | Cannot connect to MyID |
| 6 | MyId auth error | Authentication failed |
| 7 | Client blocked | Account blocked |
| 8 | No paid requests | Out of credits |
| 10 | Face not found | No face detected in image |
| 11 | Bad or blurry | Image quality too low |
| 12 | Multiple faces | More than one face detected |
| 13 | Grayscale | Color image required |
| 14 | Unsupported image type | Invalid image format |
| 15 | Eyes not found | Cannot detect eyes |
| 16 | Head rotation detected | Head rotated too much |
| 17 | Parse image error | Image parsing failed |
| 18 | Extreme lighting | Lighting conditions poor |
| 19 | Not fully shown | Face not fully visible |
| 20 | Comparison face not found | No face in comparison image |
| 21 | Could not detect all landmarks | Facial landmarks incomplete |
| 22 | Artifact detected | Glare or artifacts present |
| 23 | Box Go server error | Box Go service error |
| 24 | Box Go connection error | Cannot connect to Box Go |
| 25 | Soft time limit exceeded | Timeout |
| 26 | Box Admin server error | Admin service error |
| 27 | Presentation attack detected | Spoofing detected |

### Exception Handling

```python
from myid_service_complete import (
    MyIDException,
    MyIDValidationError,
    MyIDConnectionError,
    MyIDNotFoundError,
    MyIDAuthenticationError,
    MyIDStateCode
)

try:
    result = service.verify_sync(...)
    
except MyIDValidationError as e:
    # Input validation or image quality issues (400)
    if e.code == MyIDStateCode.FACE_NOT_FOUND:
        print("No face detected in image")
    elif e.code == MyIDStateCode.BAD_OR_BLURRY:
        print("Image quality too low")
    elif e.code == MyIDStateCode.MULTIPLE_FACES:
        print("Multiple faces detected")
    elif e.code == MyIDStateCode.HEAD_ROTATION_DETECTED:
        print("Head rotation too large")
    # ... handle other codes
    
except MyIDConnectionError as e:
    # Network or service issues (500)
    print(f"Cannot connect to MyID: {e.message}")
    # Retry logic or fallback
    
except MyIDNotFoundError as e:
    # Resource not found (404)
    print(f"Task not found: {e.message}")
    
except MyIDAuthenticationError as e:
    # Auth issues (401)
    print(f"Authentication failed: {e.message}")
    # Re-authenticate
    
except MyIDException as e:
    # Generic MyID error
    print(f"MyID error: {e.message}")
    print(f"Code: {e.code}, Status: {e.status_code}")
```

---

## Image Requirements

### From Mobile App (camera_image and id_image)

1. **Face presence**: Full face must be visible
2. **No pre-processing**: Original photo without cropping/compression
3. **Face detection**: Face must be detected in lens
4. **Open face**: No masks, glasses, or obstructions
5. **Single largest face**: If multiple faces, use largest
6. **Max rotation**: ±10 degrees (left-right and up-down)
7. **Eye closure test**: Required
8. **Blurriness check**: Required
9. **Photo size**: 300 KB - 1.5 MB
10. **Format**: JPG, JPEG, PNG (preferred)
11. **Resolution**: 480p
12. **Border distance**: ≥15px sides, ≥30px top/bottom
13. **Face in oval**: 70-100% of oval space

### From Webcam (camera_image and id_image)

1. **Face presence**: Full frontal face
2. **No pre-processing**: Original without modifications
3. **Photo size**: 300 KB - 1.5 MB
4. **Format**: JPG, JPEG, PNG (preferred)
5. **Camera**: ≥3 megapixels with autofocus
6. **Resolution**: 720p or 1080p
7. **Border distance**: ≥15px sides, ≥30px top/bottom
8. **Face in oval**: 70-99% of oval space

### Oval Positioning

**Smartphones:**
```
Oval should be 28dp from screen edges (top, bottom, left, right)
```

**Tablets:**
```
Oval should be 72dp from screen edges (top, bottom, left, right)
```

---

## Testing

### Unit Tests

```python
import unittest
from unittest.mock import Mock, patch

class TestMyIDBoxService(unittest.TestCase):
    
    def setUp(self):
        self.service = MyIDBoxService(base_url="http://test.local")
    
    @patch('requests.Session.request')
    def test_verify_sync_success(self, mock_request):
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'state': {'code': 1, 'message': 'OK'},
            'data': {
                'is_alive': True,
                'is_recognized': True,
                'person_id': 'AA1234567',
                'external_id': 123,
                'details': {
                    'liveness_blurriness': 85.5,
                    'comparison_value': 0.92
                }
            }
        }
        mock_request.return_value = mock_response
        
        # Test
        result = self.service.verify_sync(
            request_type=RequestType.LIVENESS_COMPARISON,
            camera_image="base64_camera",
            external_id=123,
            id_image="base64_id"
        )
        
        # Assert
        self.assertTrue(result.is_alive)
        self.assertTrue(result.is_recognized)
        self.assertEqual(result.person_id, 'AA1234567')
        self.assertAlmostEqual(result.details.comparison_value, 0.92)
    
    def test_settings_validation(self):
        # Test invalid blink_threshold
        with self.assertRaises(ValueError):
            settings = VerificationSettings(blink_threshold=2.0)
            settings.validate()
        
        # Test invalid comparison_threshold
        with self.assertRaises(ValueError):
            settings = VerificationSettings(comparison_threshold=1.5)
            settings.validate()
```

### Integration Tests

```python
class TestMyIDIntegration(unittest.TestCase):
    """Integration tests (requires MyID service running)"""
    
    @classmethod
    def setUpClass(cls):
        cls.service = MyIDBoxService()
        # Load test images
        with open('tests/fixtures/camera_photo.jpg', 'rb') as f:
            cls.camera_image = base64.b64encode(f.read()).decode()
        with open('tests/fixtures/passport_photo.jpg', 'rb') as f:
            cls.passport_image = base64.b64encode(f.read()).decode()
    
    def test_health_check(self):
        health = self.service.healthcheck()
        self.assertEqual(health['state'], 'Ok')
    
    def test_full_verification_workflow(self):
        result = self.service.verify_with_polling(
            request_type=RequestType.LIVENESS_COMPARISON,
            camera_image=self.camera_image,
            external_id=999999,
            id_image=self.passport_image,
            max_retries=5
        )
        
        self.assertIsNotNone(result.task_id)
        self.assertIsNotNone(result.is_alive)
        self.assertIsNotNone(result.is_recognized)
```

---

## Performance Optimization

### Connection Pooling

```python
# Use session for connection pooling (already implemented)
service = MyIDBoxService()
# Session reused across requests
```

### Caching Passport Photos

```python
# First crossing: provide passport photo
result1 = service.verify_sync(
    request_type=RequestType.COMPARISON_ONLY,
    camera_image=camera1,
    external_id=1001,
    person_id="AA1234567",
    id_image=passport_photo  # Cached on server
)

# Subsequent crossings: use person_id only
result2 = service.verify_sync(
    request_type=RequestType.COMPARISON_ONLY,
    camera_image=camera2,
    external_id=1002,
    person_id="AA1234567"  # Uses cached photo
    # No id_image needed!
)
```

### Async Processing

```python
# Start multiple verifications in parallel
from concurrent.futures import ThreadPoolExecutor

def verify_person(data):
    return service.verify_with_polling(**data)

with ThreadPoolExecutor(max_workers=5) as executor:
    futures = [
        executor.submit(verify_person, person_data)
        for person_data in batch_of_people
    ]
    results = [f.result() for f in futures]
```

---

## Monitoring and Logging

### Structured Logging

```python
import logging

logger = logging.getLogger('myid_service')

# Log verification attempts
logger.info(
    "Verification started",
    extra={
        'crossing_id': crossing_id,
        'passport_number': passport_number,
        'checkpoint': checkpoint_code
    }
)

# Log results
logger.info(
    "Verification completed",
    extra={
        'crossing_id': crossing_id,
        'is_alive': result.is_alive,
        'is_recognized': result.is_recognized,
        'comparison_value': result.details.comparison_value
    }
)
```

### Metrics Collection

```python
from django.core.cache import cache
import time

def track_verification_metrics(func):
    """Decorator to track verification metrics"""
    def wrapper(*args, **kwargs):
        start_time = time.time()
        
        try:
            result = func(*args, **kwargs)
            duration = time.time() - start_time
            
            # Track success
            cache.incr('myid:verifications:success', 1)
            cache.lpush('myid:durations', duration)
            
            return result
            
        except MyIDException as e:
            duration = time.time() - start_time
            
            # Track failure
            cache.incr('myid:verifications:failure', 1)
            cache.incr(f'myid:errors:{e.code}', 1)
            
            raise
    
    return wrapper

@track_verification_metrics
def verify_border_crossing(...):
    # Your verification logic
    pass
```

---

## Troubleshooting

### Common Issues

#### Issue: "Face not found" error

**Solution:**
- Check image quality and lighting
- Ensure face is fully visible
- Verify face is within recommended distance
- Enable detailed logging to see image characteristics

#### Issue: Connection timeout

**Solution:**
- Check network connectivity to MyID service
- Increase timeout setting: `MYID_BOX_TIMEOUT=60`
- Verify firewall rules allow outbound connections
- Check MyID service health

#### Issue: "Multiple faces" error

**Solution:**
- Enable `single_face_only=True` in settings
- Crop image to show only person being verified
- Use better camera positioning

#### Issue: Token expired (Cloud)

**Solution:**
- Automatically handled by `verify_with_polling`
- Manually refresh: `service.refresh_access_token()`
- Store tokens in database/cache for reuse

#### Issue: Low comparison score

**Solution:**
- Lower `comparison_threshold` (e.g., from 0.7 to 0.6)
- Improve camera/lighting conditions
- Use higher quality passport scan
- Retake photo

---

## Security Considerations

### 1. API Credentials

```python
# ✗ BAD: Hardcoded credentials
MYID_CLOUD_USERNAME = "airport_user"

# ✓ GOOD: Use environment variables
MYID_CLOUD_USERNAME = os.getenv('MYID_CLOUD_USERNAME')
```

### 2. Token Storage

```python
# Store tokens securely in database or Redis
from django.core.cache import cache

def get_myid_token():
    token = cache.get('myid:access_token')
    if not token:
        service = MyIDCloudService()
        tokens = service.authenticate()
        cache.set('myid:access_token', tokens.access_token, 86400)  # 24h
        cache.set('myid:refresh_token', tokens.refresh_token, 2592000)  # 30d
        token = tokens.access_token
    return token
```

### 3. Audit Logging

```python
# Log all verification attempts
AuditLog.objects.create(
    action='myid_verification',
    user=request.user,
    crossing_id=crossing_id,
    passport_number=passport_number,
    result='approved' if approved else 'denied',
    details={
        'is_alive': result.is_alive,
        'is_recognized': result.is_recognized,
        'similarity': result.details.comparison_value
    }
)
```

### 4. Rate Limiting

```python
from django.core.cache import cache

def check_rate_limit(passport_number):
    key = f'myid:ratelimit:{passport_number}'
    attempts = cache.get(key, 0)
    
    if attempts >= 5:  # Max 5 attempts per minute
        raise Exception("Rate limit exceeded")
    
    cache.set(key, attempts + 1, 60)  # 1 minute expiry
```

---

## Production Deployment

### 1. Environment Configuration

```bash
# Production .env
MYID_BOX_BASE_URL=https://myid-box.prod.local
MYID_BOX_TIMEOUT=50

MYID_CLOUD_BASE_URL=https://myid-cloud.uzinfocom.uz
MYID_CLOUD_USERNAME=airport_prod_user
MYID_CLOUD_PASSWORD=strong_production_password

MYID_BASE_URL=https://myid-api.prod.local
MYID_TIMEOUT=30

# Retry settings for production
MYID_MAX_RETRIES=15
MYID_POLL_INTERVAL=1.5
```

### 2. Django Settings

```python
# settings/production.py

# MyID timeouts
MYID_BOX_TIMEOUT = 50
MYID_CLOUD_TIMEOUT = 5
MYID_TIMEOUT = 30

# Connection pool
MYID_CONNECTION_POOL_SIZE = 20

# Logging
LOGGING['loggers']['myid_service'] = {
    'handlers': ['file', 'sentry'],
    'level': 'WARNING',  # Only warnings and errors in production
}
```

### 3. Health Checks

```python
# health_check.py
from django.http import JsonResponse

def myid_health_check(request):
    """Health check endpoint for monitoring"""
    try:
        # Check Box service
        box_service = MyIDBoxService()
        box_health = box_service.healthcheck()
        
        # Check Face Search service
        search_service = MyIDFaceSearchService()
        search_exists = search_service.exists("HEALTH_CHECK")
        
        return JsonResponse({
            'status': 'healthy',
            'box_service': box_health.get('state'),
            'search_service': 'ok' if search_exists is not None else 'error'
        })
        
    except Exception as e:
        return JsonResponse({
            'status': 'unhealthy',
            'error': str(e)
        }, status=500)
```

### 4. Monitoring

```python
# Monitor key metrics
from prometheus_client import Counter, Histogram

myid_verifications_total = Counter(
    'myid_verifications_total',
    'Total MyID verifications',
    ['result', 'type']
)

myid_verification_duration = Histogram(
    'myid_verification_duration_seconds',
    'MyID verification duration'
)

# Track in your code
with myid_verification_duration.time():
    result = service.verify_with_polling(...)
    
myid_verifications_total.labels(
    result='success' if result.is_alive else 'failure',
    type='liveness_comparison'
).inc()
```

---

## Support and Maintenance

### Version Information

- **Implementation Version**: 1.0.0
- **MyID Box API**: Based on official documentation
- **MyID Cloud API**: Based on official documentation
- **Python**: 3.11+
- **Django**: 5.2+

### Changelog

**v1.0.0** (2025-01-XX)
- Initial complete implementation
- Box on Premise support (sync/async)
- Cloud API support with OAuth
- 1:N Face Search support
- Comprehensive error handling
- Full documentation

### Contributing

When contributing improvements:

1. Follow SOLID principles
2. Add comprehensive docstrings
3. Include type hints
4. Write unit tests
5. Update documentation
6. Log significant operations

### Contact

For issues related to:
- **MyID Service**: Contact MyID support
- **This Implementation**: Contact development team

---

## License

This implementation is part of the Airport Border Control System.
Proprietary and confidential.

---

## Appendix

### A. Complete Type Definitions

See `myid_service_complete.py` for all dataclasses and enums.

### B. All Error Codes

See "Error Handling" section for complete list.

### C. Settings Reference

See `myid_settings.py` for all configuration options.

### D. Usage Examples

See `myid_usage_examples.py` for 13+ complete examples.

---

**Last Updated**: January 2025
**Documentation Version**: 1.0.0