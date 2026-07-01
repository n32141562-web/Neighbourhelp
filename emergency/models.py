from django.db import models
from django.contrib.auth.models import User


EMERGENCY_TYPES = [
    ('medical',  '🚑 Medical Emergency'),
    ('fire',     '🔥 Fire Emergency'),
    ('flood',    '🌊 Flood / Water'),
    ('power',    '⚡ Power Outage'),
    ('security', '🚨 Security Threat'),
    ('accident', '🚗 Accident'),
    ('other',    '🆘 Other'),
]

STATUS_CHOICES = [
    ('pending',     'Pending'),
    ('in_progress', 'In Progress'),
    ('resolved',    'Resolved'),
]

HELP_STATUS = [
    ('offered',  'Offered'),
    ('accepted', 'Accepted'),
    ('declined', 'Declined'),
]

NOTIF_TYPES = [
    ('request',   'New Request'),
    ('help',      'Help Offered'),
    ('accepted',  'Help Accepted'),
    ('resolved',  'Request Resolved'),
    ('system',    'System'),
    ('emergency', 'Emergency Alert'),
]

REPORT_REASONS = [
    ('fake',        '🚫 Fake / False Emergency'),
    ('spam',        '📢 Spam or Duplicate'),
    ('abusive',     '⚠️ Abusive / Inappropriate Content'),
    ('misleading',  '❓ Misleading Information'),
    ('other',       '🔹 Other'),
]


class EmergencyRequest(models.Model):
    requester       = models.ForeignKey(User, on_delete=models.CASCADE, related_name='emergency_requests')
    emergency_type  = models.CharField(max_length=20, choices=EMERGENCY_TYPES)
    description     = models.TextField()
    location        = models.CharField(max_length=255)
    status          = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    is_approved     = models.BooleanField(default=True)
    created_at      = models.DateTimeField(auto_now_add=True)
    updated_at      = models.DateTimeField(auto_now=True)
    resolved_at     = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.get_emergency_type_display()}] by {self.requester.username} – {self.status}"

    def get_status_color(self):
        return {'pending': 'warning', 'in_progress': 'accent', 'resolved': 'success'}.get(self.status, 'accent')

    def get_type_color(self):
        return {
            'medical':  '#ff4d6d',
            'fire':     '#ff7c00',
            'flood':    '#00b4d8',
            'power':    '#ffaa00',
            'security': '#9b5de5',
            'accident': '#f15bb5',
            'other':    '#6C63FF',
        }.get(self.emergency_type, '#6C63FF')

    @property
    def accepted_help(self):
        return self.help_offers.filter(status='accepted').first()

    @property
    def pending_help_count(self):
        return self.help_offers.filter(status='offered').count()


class HelpOffer(models.Model):
    request    = models.ForeignKey(EmergencyRequest, on_delete=models.CASCADE, related_name='help_offers')
    helper     = models.ForeignKey(User, on_delete=models.CASCADE, related_name='help_offers')
    message    = models.TextField(blank=True)
    status     = models.CharField(max_length=20, choices=HELP_STATUS, default='offered')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['request', 'helper']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.helper.username} → {self.request} [{self.status}]"


class Notification(models.Model):
    user       = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title      = models.CharField(max_length=200)
    message    = models.TextField()
    notif_type = models.CharField(max_length=20, choices=NOTIF_TYPES, default='system')
    is_read    = models.BooleanField(default=False)
    link       = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{'✓' if self.is_read else '●'}] {self.user.username}: {self.title}"


class Report(models.Model):
    reporter    = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reports_made')
    request     = models.ForeignKey(EmergencyRequest, on_delete=models.CASCADE, related_name='reports')
    reason      = models.CharField(max_length=30, choices=REPORT_REASONS)
    description = models.TextField(blank=True)
    is_resolved = models.BooleanField(default=False)
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ['reporter', 'request']

    def __str__(self):
        return f"Report by {self.reporter.username} on Request #{self.request.id} [{self.reason}]"
