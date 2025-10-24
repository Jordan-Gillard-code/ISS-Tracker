import requests
from datetime import datetime
import math
import smtplib
import time

MY_LAT = 49.282730
MY_LONG = -123.120735

my_email = "example...@gmail.com" #Email to send from
password = "example..." #Google App Password
recipient_email = "example...@yahoo.com"

def is_iss_close():
    response = requests.get(url="http://api.open-notify.org/iss-now.json")
    response.raise_for_status()

    data = response.json()

    latitude = float(data['iss_position']["latitude"])
    longitude = float(data['iss_position']["longitude"])

    iss_lat_dist = latitude - MY_LAT
    iss_lng_dist = longitude - MY_LONG
    abs_dist = math.sqrt(iss_lat_dist**2 + iss_lng_dist**2)
    # print(f"Lat dist: {iss_lat_dist} = ISS Lat: {latitude} - My Lat: {MY_LAT}, Lng dist: {iss_lng_dist} = ISS Lng: {longitude} - My Lng: {MY_LONG}")

    if abs_dist < 5:
        return True
    else:
        return False

def utc_convert_to_pst(time):
    time = time - 7
    if time < 0:
        time += 24
    return time

def get_sunrise_sunset():
    parameters = {
        "lat":MY_LAT,
        "lng":MY_LONG,
        "formatted":0,
    }

    response = requests.get(url="https://api.sunrise-sunset.org/json", params=parameters)
    response.raise_for_status()
    data = response.json()

    sunrise = data["results"]["sunrise"]
    sunset = data["results"]["sunset"]

    sunrise_utc = int(sunrise.split("T")[1].split(":")[0])
    sunrise_pst = utc_convert_to_pst(sunrise_utc)

    sunset_utc = int(sunset.split("T")[1].split(":")[0])
    sunset_pst = utc_convert_to_pst(sunset_utc)

    return sunrise_pst, sunset_pst

def is_nighttime():
    sunrise, sunset = get_sunrise_sunset()
    time_now = datetime.now().hour
    if sunset <= time_now < 24 or time_now <= sunrise:
        return True
    else:
        return False

while True:
    if is_nighttime() and is_iss_close():
        with smtplib.SMTP("smtp.gmail.com", port=587) as connection:
            connection.starttls()
            connection.login(user=my_email, password=password)
            connection.sendmail(from_addr=my_email,
                                to_addrs=recipient_email,
                                msg="LOOK UP"
                                )
    else:
        print(f"Night time? {is_nighttime()}, ISS Close? {is_iss_close()}")

    time.sleep(60)

