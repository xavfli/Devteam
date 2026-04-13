from django import forms
from django.contrib.auth.models import User

from .models import Profile, Project, Task
from .translations import translate_text


class DeveloperCreateForm(forms.Form):
    """Manager yangi developer hisobini yaratishi uchun forma."""

    username = forms.CharField(label='Login', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control'}))
    first_name = forms.CharField(label='Ism', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(label='Familiya', max_length=150, required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(label='Email', required=False, widget=forms.EmailInput(attrs={'class': 'form-control'}))
    password = forms.CharField(label='Parol', widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    specialization = forms.ChoiceField(label="Yo'nalish", choices=Profile.SPECIALIZATION_CHOICES, widget=forms.Select(attrs={'class': 'form-select'}))
    phone_number = forms.CharField(label='Telefon raqam', required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+998 90 123 45 67'}))
    telegram_username = forms.CharField(label='Telegram username', required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    telegram_chat_id = forms.CharField(label='Telegram chat id', required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    avatar = forms.FileField(label='Avatar rasmi', required=False, widget=forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.label = translate_text(field.label)

    def clean_username(self):
        """Login takrorlanmasligini tekshiradi."""
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError('Bu login band. Boshqa login tanlang.')
        return username

    def save(self):
        """Developer user va unga bog'langan profil yaratadi."""
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            password=self.cleaned_data['password'],
            first_name=self.cleaned_data['first_name'],
            last_name=self.cleaned_data['last_name'],
            email=self.cleaned_data['email'],
        )
        Profile.objects.create(
            user=user,
            role=Profile.ROLE_DEVELOPER,
            specialization=self.cleaned_data['specialization'],
            phone_number=self.cleaned_data['phone_number'],
            telegram_username=self.cleaned_data['telegram_username'].lstrip('@'),
            telegram_chat_id=self.cleaned_data['telegram_chat_id'],
            avatar=self.cleaned_data.get('avatar'),
        )
        return user


class ProfileEditForm(forms.Form):
    """User va Profile ma'lumotlarini bitta sahifada tahrirlash formasi."""

    first_name = forms.CharField(label='Ism', max_length=150, widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(label='Familiya', max_length=150, required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(label='Email', required=False, widget=forms.EmailInput(attrs={'class': 'form-control'}))
    specialization = forms.ChoiceField(label="Yo'nalish", choices=Profile.SPECIALIZATION_CHOICES, required=False, widget=forms.Select(attrs={'class': 'form-select'}))
    phone_number = forms.CharField(label='Telefon raqam', required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+998 90 123 45 67'}))
    telegram_username = forms.CharField(label='Telegram username', required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    telegram_chat_id = forms.CharField(label='Telegram chat id', required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    avatar = forms.FileField(label='Avatar rasmi', required=False, widget=forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}))
    password = forms.CharField(label='Yangi parol', required=False, help_text="Bo'sh qoldirilsa parol o'zgarmaydi.", widget=forms.PasswordInput(attrs={'class': 'form-control'}))

    def __init__(self, *args, user=None, **kwargs):
        """Forma boshlang'ich qiymatlarini user/profildan oladi."""
        self.user = user
        initial = kwargs.pop('initial', {})
        if user:
            initial.update({
                'first_name': user.first_name,
                'last_name': user.last_name,
                'email': user.email,
                'specialization': user.profile.specialization,
                'phone_number': user.profile.phone_number,
                'telegram_username': user.profile.telegram_username,
                'telegram_chat_id': user.profile.telegram_chat_id,
            })
        super().__init__(*args, initial=initial, **kwargs)
        for _, field in self.fields.items():
            field.label = translate_text(field.label)
            if field.help_text:
                field.help_text = translate_text(field.help_text)

    def save(self):
        """User va profile ma'lumotlarini saqlaydi."""
        self.user.first_name = self.cleaned_data['first_name']
        self.user.last_name = self.cleaned_data['last_name']
        self.user.email = self.cleaned_data['email']
        if self.cleaned_data['password']:
            self.user.set_password(self.cleaned_data['password'])
        self.user.save()

        profile = self.user.profile
        profile.specialization = self.cleaned_data['specialization'] if profile.role == Profile.ROLE_DEVELOPER else ''
        profile.phone_number = self.cleaned_data['phone_number']
        profile.telegram_username = self.cleaned_data['telegram_username'].lstrip('@')
        profile.telegram_chat_id = self.cleaned_data['telegram_chat_id']
        if self.cleaned_data.get('avatar'):
            profile.avatar = self.cleaned_data['avatar']
        profile.save()
        return self.user


class ProjectForm(forms.ModelForm):
    """Manager yangi loyiha yaratishi uchun forma."""

    class Meta:
        model = Project
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for _, field in self.fields.items():
            field.label = translate_text(field.label)


class TaskForm(forms.ModelForm):
    """Manager developerga vazifa biriktirishi uchun forma."""

    class Meta:
        model = Task
        fields = ['project', 'title', 'description', 'assigned_to', 'start_date', 'deadline', 'submission_file']
        widgets = {
            'project': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'assigned_to': forms.Select(attrs={'class': 'form-select'}),
            'start_date': forms.DateInput(attrs={'class': 'form-control date-compact', 'type': 'date'}),
            'deadline': forms.DateInput(attrs={'class': 'form-control date-compact', 'type': 'date'}),
            'submission_file': forms.FileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, manager=None, fixed_project=None, **kwargs):
        """Formadagi loyiha va developer tanlovlarini managerga moslab cheklaydi."""
        super().__init__(*args, **kwargs)
        self.fixed_project = fixed_project
        developers = User.objects.filter(profile__role=Profile.ROLE_DEVELOPER, is_active=True).order_by('first_name', 'username')
        self.fields['assigned_to'].queryset = developers
        if manager:
            if manager.is_superuser:
                self.fields['project'].queryset = Project.objects.all().order_by('name')
            else:
                self.fields['project'].queryset = Project.objects.filter(manager=manager).order_by('name')
        if fixed_project:
            self.fields['project'].initial = fixed_project
            self.fields['project'].widget = forms.HiddenInput()
        for _, field in self.fields.items():
            field.label = translate_text(field.label)

    def clean_project(self):
        """Agar loyiha oldindan tanlangan bo'lsa, uni o'zgartirishga yo'l qo'ymaydi."""
        if self.fixed_project:
            return self.fixed_project
        return self.cleaned_data['project']

    def clean(self):
        """Deadline boshlanish sanasidan oldin bo'lmasligini tekshiradi."""
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        deadline = cleaned_data.get('deadline')
        if self.fixed_project:
            cleaned_data['project'] = self.fixed_project
        if start_date and deadline and deadline < start_date:
            raise forms.ValidationError('Tugash muddati boshlanish sanasidan oldin bo‘lmasin.')
        return cleaned_data


class DeveloperTaskForm(forms.ModelForm):
    """Developer status, fayl va komment bilan topshirishi uchun forma."""

    class Meta:
        model = Task
        fields = ['status', 'submission_file', 'developer_comment']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'}),
            'submission_file': forms.FileInput(attrs={'class': 'form-control'}),
            'developer_comment': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Bajarilgan ish haqida komment yozing...'}),
        }
        labels = {
            'developer_comment': 'Komment',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for _, field in self.fields.items():
            field.label = translate_text(field.label)


class ManagerTaskFileForm(forms.ModelForm):
    """Manager taskga biriktiriladigan faylni yuklashi yoki yangilashi uchun forma."""

    class Meta:
        model = Task
        fields = ['submission_file']
        widgets = {
            'submission_file': forms.FileInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'submission_file': 'Vazifa fayli',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for _, field in self.fields.items():
            field.label = translate_text(field.label)
