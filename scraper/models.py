from django.db import models
from django.utils import timezone


class SearchLog(models.Model):

    SEARCH_TYPES = [
        ('CASE_SEARCH', 'Case Search'),
        ('CAUSE_LIST_DOWNLOAD', 'Cause List Download'),
    ]

    STATUS_CHOICES = [
        ('SUCCESS', 'Success'),
        ('FAILED', 'Failed'),
        ('ERROR', 'Error'),
    ]

    search_type = models.CharField(max_length=50, choices=SEARCH_TYPES)
    timestamp = models.DateTimeField(auto_now_add=True)


    parameters = models.TextField(help_text="JSON string of search parameters")


    result_count = models.IntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='SUCCESS')
    error_message = models.TextField(blank=True, null=True)


    cnr_number = models.CharField(max_length=50, blank=True, null=True)
    case_type = models.CharField(max_length=20, blank=True, null=True)
    case_number = models.CharField(max_length=50, blank=True, null=True)
    case_year = models.CharField(max_length=10, blank=True, null=True)


    court_complex = models.CharField(max_length=200, blank=True, null=True)
    search_date = models.DateField(blank=True, null=True)

    def __str__(self):
        if self.search_type == 'CASE_SEARCH':
            case_ref = self.cnr_number or f"{self.case_type}/{self.case_number}/{self.case_year}"
            return f"Case Search: {case_ref} - {self.timestamp.strftime('%Y-%m-%d %H:%M')}"
        else:
            return f"Cause List: {self.court_complex} - {self.timestamp.strftime('%Y-%m-%d %H:%M')}"

    class Meta:
        ordering = ['-timestamp']
        verbose_name = 'Search Log'
        verbose_name_plural = 'Search Logs'


class CaseListing(models.Model):


    LISTING_STATUS = [
        ('LISTED', 'Listed'),
        ('NOT_LISTED', 'Not Listed'),
        ('ADJOURNED', 'Adjourned'),
        ('DISPOSED', 'Disposed'),
    ]


    cnr_number = models.CharField(max_length=50, unique=True, blank=True, null=True)
    case_type = models.CharField(max_length=20)
    case_number = models.CharField(max_length=50)
    case_year = models.CharField(max_length=10)

    parties = models.TextField()
    court_name = models.CharField(max_length=200)
    filing_date = models.DateField(blank=True, null=True)
    case_status = models.CharField(max_length=100, default='Pending')


    listing_date = models.DateField()
    is_listed = models.BooleanField(default=False)
    serial_number = models.CharField(max_length=20, blank=True, null=True)
    court_room = models.CharField(max_length=200, blank=True, null=True)
    purpose = models.CharField(max_length=100, blank=True, null=True)
    listing_time = models.TimeField(blank=True, null=True)
    bench = models.CharField(max_length=50, blank=True, null=True)
    listing_status = models.CharField(max_length=20, choices=LISTING_STATUS, default='NOT_LISTED')


    pdf_available = models.BooleanField(default=False)
    pdf_path = models.CharField(max_length=500, blank=True, null=True)
    last_updated = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.case_type} {self.case_number}/{self.case_year} - {self.listing_date}"

    class Meta:
        ordering = ['listing_date', 'serial_number']
        indexes = [
            models.Index(fields=['cnr_number']),
            models.Index(fields=['case_type', 'case_number', 'case_year']),
            models.Index(fields=['listing_date']),
        ]
        verbose_name = 'Case Listing'
        verbose_name_plural = 'Case Listings'


class CauseListDownload(models.Model):


    court_complex = models.CharField(max_length=200)
    court_name = models.CharField(max_length=200)
    download_date = models.DateField()
    filename = models.CharField(max_length=500)
    file_path = models.CharField(max_length=500)
    cases_count = models.IntegerField(default=0)
    total_cases = models.IntegerField(default=0)
    download_timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Cause List: {self.court_complex} - {self.download_date}"

    class Meta:
        ordering = ['-download_timestamp']
        verbose_name = 'Cause List Download'
        verbose_name_plural = 'Cause List Downloads'


class CourtComplex(models.Model):


    STATE_CHOICES = [
        ('KERALA', 'Kerala'),
        ('TAMIL_NADU', 'Tamil Nadu'),
        ('KARNATAKA', 'Karnataka'),

    ]

    complex_code = models.CharField(max_length=20, unique=True)
    complex_name = models.CharField(max_length=200)
    state = models.CharField(max_length=50, choices=STATE_CHOICES, default='KERALA')
    district = models.CharField(max_length=100)
    address = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.complex_name} - {self.district}"

    class Meta:
        ordering = ['state', 'district', 'complex_name']
        verbose_name = 'Court Complex'
        verbose_name_plural = 'Court Complexes'


