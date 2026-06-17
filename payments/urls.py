from django.urls import path

from . import views


urlpatterns = [
    path("<str:booking_code>/pay/", views.submit_payment, name="payment_submit"),
]
