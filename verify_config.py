from netmiko import ConnectHandler

device = {
    "device_type": "cisco_xe",
    "host": "10.10.20.48",
    "port": 22,
    "username": "developer",
    "password": "C1sco12345",
    "secret": "C1sco12345",
}

connection = ConnectHandler(**device)
connection.enable()

running_cfg = connection.send_command("show running-config")
banner_cfg = connection.send_command("show running-config | include banner")
enc_cfg = connection.send_command("show running-config | include password-encryption")

connection.disconnect()

print("=== PASSWORD ENCRYPTION ===")
print(enc_cfg if enc_cfg else "Not found")

print("\n=== BANNER ===")
print(banner_cfg if banner_cfg else "Not found")
