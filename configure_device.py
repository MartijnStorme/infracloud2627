from netmiko import ConnectHandler

device = {
    "device_type": "cisco_xe",
    "host": "10.10.20.48",
    "port": 22,
    "username": "developer",
    "password": "C1sco12345",
    "secret": "C1sco12345",
}

config_commands = [
    "service password-encryption",
    "banner motd #Unauthorized access is prohibited#",
]

connection = ConnectHandler(**device)
connection.enable()

output = connection.send_config_set(config_commands)
print("Configuration Output:")
print(output)

save_output = connection.save_config()
print("Save Output:")
print(save_output)

connection.disconnect()
