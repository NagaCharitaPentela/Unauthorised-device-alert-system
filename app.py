import streamlit as st
import pandas as pd
import time
import smtplib
from email.mime.text import MIMEText
from datetime import datetime
from scanner import scan_network
import winsound
import random

st.title("Real-Time Unauthorized Device Alert System")

ip_range = st.text_input("Enter Network Range (Example: 10.210.22.0/24)")

# ---------- EMAIL SETTINGS ----------
sender_email = "nagacharitap@gmail.com"
receiver_email = "nagacharitap@gmail.com"
password = "vvyd rolf mzgw deko"

def send_email(ip, mac, score):
    message = f"ALERT! Unauthorized device detected\nIP: {ip}\nMAC: {mac}\nRisk Score: {score}"
    msg = MIMEText(message)
    msg['Subject'] = "IoT Security Alert"
    msg['From'] = sender_email
    msg['To'] = receiver_email

    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login(sender_email, password)
    server.sendmail(sender_email, receiver_email, msg.as_string())
    server.quit()

# ---------- CONTINUOUS SCAN ----------
if st.button("Start Continuous Monitoring"):

    st.success("Monitoring started... Scanning every 20 seconds")

    authorized = pd.read_csv("authorized_devices.csv")

    while True:

        devices = scan_network(ip_range)

        for device in devices:

            ip = device["ip"]
            mac = device["mac"]

            match = authorized[authorized["mac"] == mac]

            if not match.empty:
                status = "AUTHORIZED"
                risk_score = 0
                st.success(f"Authorized Device: {ip} ({mac})")

            else:
                st.error(f"Unauthorized Device Detected: {ip} ({mac})")

                # ---------- RISK SCORE ----------
                risk_score = 10

                if random.choice([True, False]):
                    risk_score += 40

                if random.choice([True, False]):
                    risk_score += 20

                if random.choice([True, False]):
                    risk_score += 10

                # ---------- STATUS ----------
                if risk_score <= 30:
                    status = "IGNORE"
                    st.info(f"Risk Score: {risk_score}")

                elif risk_score <= 60:
                    status = "WARNING"
                    st.warning(f"Risk Score: {risk_score}")

                else:
                    status = "ALERT"
                    st.error(f"Risk Score: {risk_score} (ALERT)")

                    # SOUND ALERT
                    winsound.Beep(1000, 1000)

                    # EMAIL ALERT
                    send_email(ip, mac, risk_score)

            # ---------- DEVICE TABLE ----------
            device_data = {
                "Time": datetime.now(),
                "IP Address": ip,
                "MAC Address": mac,
                "Risk Score": risk_score,
                "Status": status
            }

            st.table(pd.DataFrame([device_data]))

            # ---------- SAVE LOG ----------
            log = {
                "time": datetime.now(),
                "ip": ip,
                "mac": mac,
                "risk_score": risk_score,
                "status": status
            }

            df = pd.DataFrame([log])
            df.to_csv("logs.csv", mode="a", header=False, index=False)

        time.sleep(20)