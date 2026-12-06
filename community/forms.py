from django import forms
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.utils.text import slugify

from .models import (
    CommunitySection,
    CommunitySectionRequest,
    ContentReport,
    Discussion,
    Reply,
    Tag,
)


def _validate_section_name(name):
    name = name.strip()
    if CommunitySection.objects.filter(name__iexact=name).exists():
        raise ValidationError('A section with this name already exists.')

    slug = slugify(name)
    if not slug:
        raise ValidationError('Enter a name that can be used in a section URL.')
    if CommunitySection.objects.filter(slug=slug).exists():
        raise ValidationError('A section with a similar URL already exists.')
    return name


class CommunitySectionForm(forms.ModelForm):
    class Meta:
        model = CommunitySection
        fields = ('name', 'description')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def clean_name(self):
        return _validate_section_name(self.cleaned_data['name'])


class CommunitySectionRequestForm(forms.ModelForm):
    name = forms.CharField(max_length=80)
    description = forms.CharField(widget=forms.Textarea(attrs={'rows': 4}))

    class Meta:
        model = CommunitySectionRequest
        fields = ('name', 'description')

    def clean_name(self):
        return _validate_section_name(self.cleaned_data['name'])


class CommunitySectionArchiveRequestForm(forms.Form):
    reason = forms.CharField(
        required=False,
        max_length=1000,
        label='Why should this section be archived? (optional)',
        widget=forms.Textarea(
            attrs={
                'rows': 4,
                'placeholder': 'Share context for the administrator reviewing this request.',
            }
        ),
    )


class DiscussionForm(forms.ModelForm):
    tags = forms.CharField(
        required=False,
        max_length=164,
        help_text='Optional. Enter up to 5 tags separated by commas (for example: python, django).',
        widget=forms.TextInput(attrs={'placeholder': 'python, django'}),
    )

    class Meta:
        model = Discussion
        fields = ('section', 'title', 'body')
        widgets = {
            'body': forms.Textarea(attrs={'rows': 7}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        section_query = Q(archived_at__isnull=True)
        if self.instance.pk and self.instance.section_id:
            section_query |= Q(pk=self.instance.section_id)
        self.fields['section'].queryset = CommunitySection.objects.filter(
            section_query
        )
        if self.instance.pk:
            self.initial['tags'] = ', '.join(
                self.instance.tags.values_list('name', flat=True)
            )

    def clean_tags(self):
        raw_tags = self.cleaned_data.get('tags', '')
        tags = []
        seen = set()

        for raw_tag in raw_tags.split(','):
            name = raw_tag.strip().lower()
            if not name or name in seen:
                continue
            if len(name) > 30 or not name[0].isalnum() or any(
                not (character.isalnum() or character in '+#.-')
                for character in name
            ):
                raise ValidationError(
                    'Tags must start with a letter or number and contain only '
                    'letters, numbers, +, #, dots, or hyphens (up to 30 characters).'
                )
            seen.add(name)
            tags.append(name)

        if len(tags) > 5:
            raise ValidationError('Add no more than 5 tags to a discussion.')
        return tags

    def save(self, commit=True):
        discussion = super().save(commit=commit)
        if commit:
            discussion.tags.set(
                Tag.objects.get_or_create(name=name)[0]
                for name in self.cleaned_data['tags']
            )
        return discussion


class ReplyForm(forms.ModelForm):
    class Meta:
        model = Reply
        fields = ('body',)
        labels = {'body': 'Your reply'}
        widgets = {
            'body': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Share a helpful reply...'}),
        }


class ContentReportForm(forms.ModelForm):
    class Meta:
        model = ContentReport
        fields = ('reason', 'details')
        labels = {
            'reason': 'Why are you reporting this?',
            'details': 'Additional details (optional)',
        }
        widgets = {
            'details': forms.Textarea(
                attrs={
                    'rows': 4,
                    'placeholder': 'Share any context that may help moderators review this report.',
                }
            ),
        }
