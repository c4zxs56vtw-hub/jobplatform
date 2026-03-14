from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


# ─────────────────────────────────────────────────────────────
#  Manager : explique à Django comment créer un utilisateur
# ─────────────────────────────────────────────────────────────
class UserManager(BaseUserManager):

    def create_user(self, email, password=None, **extra_fields):
        # Vérifie que l'email est fourni
        if not email:
            raise ValueError("L'adresse email est obligatoire")
        # Normalise l'email (met le domaine en minuscule)
        email = self.normalize_email(email)
        # Crée l'objet user sans sauvegarder
        user = self.model(email=email, **extra_fields)
        # Hash le mot de passe (jamais en clair en base !)
        user.set_password(password)
        # Sauvegarde en base
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        # Le superuser a tous les droits
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'admin')
        return self.create_user(email, password, **extra_fields)


# ─────────────────────────────────────────────────────────────
#  Modèle User principal
# ─────────────────────────────────────────────────────────────
class User(AbstractBaseUser, PermissionsMixin):

    # Les choix possibles pour le rôle
    ROLE_CHOICES = [
        ('candidate', 'Candidat'),
        ('employer',  'Employeur'),
        ('admin',     'Administrateur'),
    ]

    # Champs de la table "accounts_user" dans PostgreSQL
    email      = models.EmailField(unique=True, verbose_name='Email')
    first_name = models.CharField(max_length=100, verbose_name='Prénom')
    last_name  = models.CharField(max_length=100, verbose_name='Nom')
    role       = models.CharField(max_length=20, choices=ROLE_CHOICES, default='candidate')
    phone      = models.CharField(max_length=20, blank=True, verbose_name='Téléphone')
    avatar     = models.ImageField(upload_to='avatars/', blank=True, null=True)

    # Champs système Django
    is_active  = models.BooleanField(default=True)
    is_staff   = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    # On connecte notre Manager
    objects = UserManager()

    # On dit à Django d'utiliser l'email comme identifiant
    USERNAME_FIELD  = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    class Meta:
        verbose_name          = 'Utilisateur'
        verbose_name_plural   = 'Utilisateurs'
        ordering              = ['-date_joined']

    def __str__(self):
        # Ce qui s'affiche dans l'admin Django
        return f'{self.first_name} {self.last_name} ({self.email})'

    @property
    def full_name(self):
        # Propriété calculée, pas stockée en BDD
        return f'{self.first_name} {self.last_name}'

    @property
    def is_candidate(self):
        return self.role == 'candidate'

    @property
    def is_employer(self):
        return self.role == 'employer'


# ─────────────────────────────────────────────────────────────
#  Profil Candidat (infos supplémentaires)
# ─────────────────────────────────────────────────────────────
class CandidateProfile(models.Model):
    # OneToOneField = relation 1 pour 1 : un user → un seul profil
    user     = models.OneToOneField(User, on_delete=models.CASCADE, related_name='candidate_profile')
    title    = models.CharField(max_length=200, blank=True, verbose_name='Titre professionnel')
    bio      = models.TextField(blank=True, verbose_name='Biographie')
    location = models.CharField(max_length=200, blank=True, verbose_name='Ville')
    linkedin = models.URLField(blank=True)
    github   = models.URLField(blank=True)
    skills   = models.JSONField(default=list, blank=True, verbose_name='Compétences')
    is_open_to_work = models.BooleanField(default=True, verbose_name='Disponible')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Profil candidat'

    def __str__(self):
        return f'Profil de {self.user.full_name}'


# ─────────────────────────────────────────────────────────────
#  Profil Employeur
# ─────────────────────────────────────────────────────────────
class EmployerProfile(models.Model):
    user             = models.OneToOneField(User, on_delete=models.CASCADE, related_name='employer_profile')
    company_name     = models.CharField(max_length=200, verbose_name='Nom de l\'entreprise')
    company_description = models.TextField(blank=True, verbose_name='Description')
    company_logo     = models.ImageField(upload_to='company_logos/', blank=True, null=True)
    website          = models.URLField(blank=True)
    industry         = models.CharField(max_length=100, blank=True, verbose_name='Secteur d\'activité')
    location         = models.CharField(max_length=200, blank=True, verbose_name='Ville')
    is_verified      = models.BooleanField(default=False, verbose_name='Entreprise vérifiée')
    created_at       = models.DateTimeField(auto_now_add=True)
    updated_at       = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Profil employeur'

    def __str__(self):
        return self.company_name