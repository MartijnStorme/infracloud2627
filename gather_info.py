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

parsed_version = connection.send_command("show version", use_textfsm=True)
interfaces = connection.send_command("show ip interface brief", use_textfsm=True)
cdp = connection.send_command("show cdp neighbors", use_textfsm=True)
routes = connection.send_command("show ip route", use_textfsm=True)

connection.disconnect()

info = parsed_version[0] if parsed_version else {}
hostname = info.get("hostname", "Unknown")
model = ", ".join(info.get("hardware", [])) or "Unknown"
serial = ", ".join(info.get("serial", [])) or "Unknown"
ios_version = info.get("version", "Unknown")

print("Device Information")
print("------------------")
print(f"Hostname: {hostname}")
print(f"Model: {model}")
print(f"Serial Number: {serial}")
print("")
print("Software Information")
print("--------------------")
print(f"IOS Version: {ios_version}")
print("")
print("Interfaces")
print("----------")
print(interfaces)
print("")
print("Connected Devices (CDP Neighbors)")
print("---------------------------------")
print(cdp)
print("")
print("Routing Table")
print("-------------")
print(routes)
