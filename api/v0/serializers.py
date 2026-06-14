# api/v1/serializers.py

from dataclasses import field
from os import write
import token
from tokenize import TokenError
from typing import Required

from django.contrib.auth.models import AbstractUser
from pydantic import fields, validators
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from core.models import Chat, UserRequest, Response, UserSettings, UserSession
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

User: type[AbstractUser] = get_user_model()

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['username'] = user.username
        token['email'] = user.email
        return token
    
    def validate(self, attrs):
        data = super().validate(attrs)
        data['user'] = UserSerializer(self.user).data

        refresh_token = data['refresh']
        refresh = RefreshToken(refresh_token)

        UserSession.objects.create(
            user=self.user, 
            refresh_token_jti= refresh['jti'],
            ip_address=self.context.get('request').META.get('REMOTE_ADDR'),
            device_info=self.context.get('request').META.get('HTTP_USER_AGENT', '')
        )
        return data

class SessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserSession
        fields = (
            'id',
            'device_info',
            'ip_address',
            'created_at',
            'is_active'
        )

class RefreshTokenSerializer(serializers.Serializer):
    refresh = serializers.CharField(required=True)

    def validate(self, attrs):
        try:
            refresh = RefreshToken(attrs['refresh'])
            data = {
                'access': str(refresh.access_token),
            }

            try:
                data['refresh'] = str(refresh)
            except TokenError:
                pass
            return data
        except TokenError:
            raise serializers.ValidationError({'refresh': "Invalid or expired token"})

class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField(required=True)

    def validate(self, attrs):
        self.refresh_token = attrs['refresh']
        return attrs
    
    def save(self, **kwargs):
        try:
            refresh = RefreshToken(self.refresh_token)
            refresh.blacklist()

            UserSession.objects.filter(refresh_token_jti=refresh['jti']).update(is_active=False)

            return True
        except TokenError:
            raise serializers.ValidationError({"refresh": "Invalid or expired token"})
    

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'email',
            'avatar',
            'full_name',
            'is_verified',
            'created_at', 
            'updated_at'
        ]
        read_only_fields = ('id')

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = (
            'username',
            'email',
            'password',
            'password2'
        )

        def validate(self, attrs):
            if attrs['passwodr'] != attrs['password2']:
                raise serializers.ValidationError({
                    "pasword": "Passwords don't match"
                })
            return attrs
        
        def create(self, validated_data):
            validated_data.pop('password2')
            user = User.objects.create_user(**validated_data)
            return user



class UserSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserSettings
        fields = ['theme', 'language', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class ChatSerializer(serializers.ModelSerializer):
    message_count = serializers.IntegerField(read_only=True, source='userrequest_set.count')
    last_message_at = serializers.DateTimeField(read_only=True, source='updated_at')

    class Meta:
        model = Chat
        fields = [
            'id', 
            'title', 
            'is_pinned', 
            'created_at', 
            'updated_at',
            'message_count',
            'last_message_at'
        ]
        read_only_fields = ['created_at', 'updated_at', 'message_count', 'last_message_at']


class ChatDetailSerializer(serializers.ModelSerializer):
    messages = serializers.SerializerMethodField()

    class Meta:
        model = Chat
        fields = ['id', 'title', 'is_pinned', 'created_at', 'updated_at', 'messages']
        read_only_fields = ['created_at', 'updated_at']

    def get_messages(self, obj):
        """Get last 20 messages in chronological order"""
        requests = obj.userrequest_set.select_related('response').order_by('-created_at')[:20]
        data = []
        
        # Reverse to show oldest first
        for req in reversed(requests):
            data.append({
                "id": req.id,
                "role": "user",
                "content": req.text,
                "created_at": req.created_at.isoformat() if req.created_at else None
            })
            
            if hasattr(req, 'response') and req.response:
                data.append({
                    "id": req.response.id,
                    "role": "assistant",
                    "content": req.response.recommendation,
                    "created_at": req.response.created_at.isoformat() if req.response.created_at else None,
                    "processing_time": req.response.processing_time
                })
        
        return data


class MessageSerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField()
    content = serializers.CharField(source='text')
    
    class Meta:
        model = UserRequest
        fields = ['id', 'content', 'role', 'created_at']
        read_only_fields = ['id', 'created_at']
    
    def get_role(self, obj):
        return 'user'


class ResponseSerializer(serializers.ModelSerializer):
    content = serializers.CharField(source='recommendation')
    role = serializers.SerializerMethodField()
    
    class Meta:
        model = Response
        fields = ['id', 'content', 'role', 'processing_time', 'created_at']
        read_only_fields = ['id', 'created_at']
    
    def get_role(self, obj):
        return 'assistant'