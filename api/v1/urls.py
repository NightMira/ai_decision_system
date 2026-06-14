# api/v1/urls.py

from django.urls import path, include


urlpatterns = [

    path(
        'auth/',
        include(
            'api.v1.auth.urls'
        )
    ),


    path(
        'users/',
        include(
            'api.v1.users.urls'
        )
    ),


    path(
        'chats/',
        include(
            'api.v1.chats.urls'
        )
    ),


    path(
        'ai/',
        include(
            'api.v1.ai.urls'
        )
    ),

]