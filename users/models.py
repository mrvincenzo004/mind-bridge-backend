from django.db import models
from django.utils import timezone
from django.contrib.auth.models import BaseUserManager,AbstractBaseUser
from django.contrib.auth.models import PermissionsMixin
import uuid

# Create your models here.
class UserManager(BaseUserManager):
    def create_user(self,email,password=None,**extra_fields):
      if not email:
          raise ValueError("Email is required")
      email=self.normalize_email(email)
      user=self.model(email=email,**extra_fields)
      if password:
          user.set_password(password)
      user.save(using=self._db)
      return user
    
    def create_superuser(self,email,password=None,**extra_fields):
        extra_fields.setdefault("role","ADMIN")
        extra_fields.setdefault("is_staff",True)
        extra_fields.setdefault("is_superuser",True)
        return self.create_user(
            email,
            password,
            **extra_fields
        )      

class User(AbstractBaseUser,PermissionsMixin):
    ROLE_CHOICES = [
        ("USER", "User"),
        ("THERAPIST", "Therapist"),
        ("ADMIN", "Admin"),
    ]

    AUTH_PROVIDER_CHOICES = [
        ("LOCAL", "Local"),
        ("AUTH0", "Auth0"),
    ]

    GENDER_CHOICES = [
        ("MALE", "Male"),
        ("FEMALE", "Female"),
        ("OTHER", "Other"),
        ("PREFER_NOT_TO_SAY", "Prefer Not To Say"),
    ] 
    
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    
    auth0_id=models.CharField(max_length=255, null=True,blank=True)
    
    auth_provider=models.CharField(
        max_length=20,
        choices=AUTH_PROVIDER_CHOICES,
        default="LOCAL"
    )
    
    first_name=models.CharField(max_length=100)
    last_name=models.CharField(max_length=100)
    email=models.EmailField(unique=True)
    phone=models.CharField(
        max_length=20,
        blank=True,
        null=True
    )
    
    profile_image=models.ImageField( 
        upload_to="profile_images/",                            
        blank=True,
        null=True
    )
    
    gender=models.CharField(
        max_length=30,
        choices=GENDER_CHOICES,
        blank=True,
        null=True
    )
    
    date_of_birth=models.DateField(
        blank=True,
        null=True
    )
    
    country=models.CharField(
        max_length=100,
        blank=True,
        null=True
    )
    
    city=models.CharField(
        max_length=20,
        blank=True,
        null=True
    )
    
    role=models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default="USER"
    )
    is_staff = models.BooleanField(default=False)
    is_active=models.BooleanField(
        default=True
    )
    is_verified = models.BooleanField(
    default=False,
    help_text="Indicates whether the user's account has been verified."
)
    created_at=models.DateTimeField(
        auto_now_add=True
    )
    updated_at=models.DateTimeField(
        auto_now=True
    )
    
    
    USERNAME_FIELD="email"
    REQUIRED_FIELDS=[]
    objects=UserManager()
    
    def __str__(self):
        return self.email
    def has_perm(self,perm,obj=None):
        return self.is_staff
    def has_module_perms(self,app_label):
        return True
    




class OTPVerification(models.Model):

    OTP_TYPE_CHOICES = [
        ("CREATE_ACCOUNT", "Create Account"),
        ("CHANGE_PASSWORD", "Change Password"),
        ("FORGOT_PASSWORD", "Forgot Password"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    email = models.EmailField()

    otp = models.CharField(max_length=6)

    otp_type = models.CharField(
        max_length=20,
        choices=OTP_TYPE_CHOICES
    )

    created_at = models.DateTimeField(auto_now_add=True)

    is_used = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.email} - {self.otp_type} - {self.otp}"