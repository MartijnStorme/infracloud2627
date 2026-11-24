from netmiko import ConnectHandler

v_device_type = "cisco_xe"
v_host = "10.10.20.48"
v_ssh_port = 22
v_username = "developer"
v_password = "C1sco12345"
v_secret = "C1sco12345"

device = {
    "device_type": v_device_type,
    "host": v_host,
    "port": v_ssh_port,
    "username": v_username,
    "password": v_password,
    "secret": v_secret,
}

connection = ConnectHandler(**device)
connection.enable()
output = connection.send_command("show ssh")
print(output)
connection.disconnect()
