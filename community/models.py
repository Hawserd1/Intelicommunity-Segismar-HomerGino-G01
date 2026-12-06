from django.conf import settings
from django.db import models, transaction
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify


class Tag(models.Model):
    name = models.CharField(max_length=30, unique=True)

    class Meta:
        ordering = ('name',)

    def __str__(self):
        return self.name


class CommunitySection(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=90, unique=True, blank=True)
    description = models.TextField()
    followers = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='followed_sections',
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    archived_at = models.DateTimeField(null=True, blank=True)
    archived_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='archived_community_sections',
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ('name',)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('community:section_detail', kwargs={'slug': self.slug})

    def archive(self, user):
        if self.archived_at is not None:
            return False

        self.archived_at = timezone.now()
        self.archived_by = user
        self.save(update_fields=('archived_at', 'archived_by'))
        return True

    @property
    def is_archived(self):
        return self.archived_at is not None

    def __str__(self):
        return self.name


class CommunitySectionRequest(models.Model):
    class Kind(models.TextChoices):
        CREATE = 'CREATE', 'Create section'
        ARCHIVE = 'ARCHIVE', 'Archive section'

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        APPROVED = 'APPROVED', 'Approved'
        REJECTED = 'REJECTED', 'Rejected'

    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='community_section_requests',
    )
    kind = models.CharField(max_length=10, choices=Kind.choices)
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
    )
    section = models.ForeignKey(
        CommunitySection,
        on_delete=models.PROTECT,
        related_name='requests',
        null=True,
        blank=True,
    )
    name = models.CharField(max_length=80, blank=True)
    description = models.TextField(blank=True)
    reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='reviewed_community_section_requests',
        null=True,
        blank=True,
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ('-created_at', '-pk')

    def __str__(self):
        return f'{self.get_kind_display()} request from {self.requested_by}'


class Discussion(models.Model):
    section = models.ForeignKey(
        CommunitySection,
        on_delete=models.PROTECT,
        related_name='discussions',
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='discussions',
    )
    title = models.CharField(max_length=200)
    body = models.TextField()
    tags = models.ManyToManyField(Tag, related_name='discussions', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ('-created_at',)

    def get_absolute_url(self):
        return reverse('community:discussion_detail', kwargs={'pk': self.pk})

    def __str__(self):
        return self.title


class Bookmark(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='discussion_bookmarks',
    )
    discussion = models.ForeignKey(
        Discussion,
        on_delete=models.CASCADE,
        related_name='bookmarks',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('-created_at', '-pk')
        constraints = [
            models.UniqueConstraint(
                fields=('user', 'discussion'),
                name='unique_user_discussion_bookmark',
            ),
        ]

    def __str__(self):
        return f'Bookmark by {self.user} on {self.discussion}'


class Reply(models.Model):
    discussion = models.ForeignKey(
        Discussion,
        on_delete=models.CASCADE,
        related_name='replies',
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='discussion_replies',
    )
    body = models.TextField()
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)
    deleted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='removed_replies',
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('created_at',)

    def __str__(self):
        return f'Reply by {self.author} on {self.discussion}'

    @transaction.atomic
    def redact(self, user):
        if self.is_deleted:
            return False

        self.body = ''
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.deleted_by = user
        self.save(update_fields=('body', 'is_deleted', 'deleted_at', 'deleted_by'))
        self.votes.all().delete()
        self.notifications.all().delete()
        return True


class Vote(models.Model):
    class Value(models.TextChoices):
        UP = 'up', 'Upvote'
        DOWN = 'down', 'Downvote'

    discussion = models.ForeignKey(
        Discussion,
        on_delete=models.CASCADE,
        related_name='votes',
        null=True,
        blank=True,
    )
    reply = models.ForeignKey(
        Reply,
        on_delete=models.CASCADE,
        related_name='votes',
        null=True,
        blank=True,
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='discussion_votes',
    )
    value = models.CharField(max_length=4, choices=Value.choices)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=('discussion', 'user'),
                condition=models.Q(discussion__isnull=False),
                name='unique_user_discussion_vote',
            ),
            models.UniqueConstraint(
                fields=('reply', 'user'),
                condition=models.Q(reply__isnull=False),
                name='unique_user_reply_vote',
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(discussion__isnull=False, reply__isnull=True)
                    | models.Q(discussion__isnull=True, reply__isnull=False)
                ),
                name='vote_has_one_target',
            ),
            models.CheckConstraint(
                condition=models.Q(value__in=('up', 'down')),
                name='vote_value_must_be_up_or_down',
            ),
        ]

    def __str__(self):
        target = self.discussion or self.reply
        return f'{self.get_value_display()} by {self.user} on {target}'


class ContentReport(models.Model):
    class Reason(models.TextChoices):
        SPAM = 'spam', 'Spam'
        HARASSMENT = 'harassment', 'Harassment or abuse'
        MISINFORMATION = 'misinformation', 'Misleading information'
        OTHER = 'other', 'Other'

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending review'
        REVIEWED = 'reviewed', 'Reviewed'
        DISMISSED = 'dismissed', 'Dismissed'

    reported_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='content_reports',
    )
    discussion = models.ForeignKey(
        Discussion,
        on_delete=models.CASCADE,
        related_name='content_reports',
        null=True,
        blank=True,
    )
    reply = models.ForeignKey(
        Reply,
        on_delete=models.CASCADE,
        related_name='content_reports',
        null=True,
        blank=True,
    )
    reason = models.CharField(max_length=20, choices=Reason.choices)
    details = models.TextField(blank=True, max_length=1000)
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='reviewed_content_reports',
        null=True,
        blank=True,
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ('-created_at',)
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(discussion__isnull=False, reply__isnull=True)
                    | models.Q(discussion__isnull=True, reply__isnull=False)
                ),
                name='content_report_has_one_target',
            ),
            models.UniqueConstraint(
                fields=('reported_by', 'discussion'),
                condition=models.Q(discussion__isnull=False),
                name='unique_reporter_discussion_report',
            ),
            models.UniqueConstraint(
                fields=('reported_by', 'reply'),
                condition=models.Q(reply__isnull=False),
                name='unique_reporter_reply_report',
            ),
        ]

    def __str__(self):
        target = self.discussion or self.reply
        return f'Report by {self.reported_by} on {target}'


class Notification(models.Model):
    class Kind(models.TextChoices):
        REPLY = 'reply', 'Reply'
        VOTE = 'vote', 'Vote'

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='sent_notifications',
        null=True,
        blank=True,
    )
    discussion = models.ForeignKey(
        Discussion,
        on_delete=models.CASCADE,
        related_name='notifications',
    )
    reply = models.ForeignKey(
        Reply,
        on_delete=models.CASCADE,
        related_name='notifications',
        null=True,
        blank=True,
    )
    kind = models.CharField(max_length=8, choices=Kind.choices)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('-created_at', '-pk')
        indexes = [
            models.Index(
                fields=('recipient', 'is_read', '-created_at'),
                name='notification_inbox_idx',
            ),
        ]

    def __str__(self):
        return f'{self.get_kind_display()} notification for {self.recipient}'
