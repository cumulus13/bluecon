#!/usr/bin/env python3

from enum import Flag
import sys
import os
import argparse
from richcolorlog import setup_logging, print_exception as tprint  # type: ignore
from licface import CustomRichHelpFormatter
import subprocess
import paramiko
import re
from typing import Dict, List, Any
from playsound import playsound

exceptions = []

if len(sys.argv) > 1 and any('--debug' == arg for arg in sys.argv):
    print("🐞 Debug mode enabled")
    os.environ["DEBUG"] = "1"
    os.environ['LOGGING'] = "1"
    os.environ.pop('NO_LOGGING', None)
    os.environ['TRACEBACK'] = "1"
    os.environ["LOGGING"] = "1"
    LOG_LEVEL = "DEBUG"
else:
    os.environ['NO_LOGGING'] = "1"
    LOG_LEVEL = "DEBUG"
    exceptions=['paramiko', 'subprocess', 'playsound']

logger = setup_logging(level=LOG_LEVEL, exceptions=exceptions)

class SSHKeyManager:
    def __init__(self):
        self.client = paramiko.SSHClient()
        self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    def connect_with_key_file(self, hostname, username, key_file, port=22):
        """Connect using private key file"""
        logger.debug(f"hostname: {hostname}")
        logger.debug(f"port: {port}")
        logger.debug(f"username: {username}")
        logger.debug(f"key_file: {key_file}")
        try:
            private_key = paramiko.RSAKey.from_private_key_file(key_file)
            self.client.connect(hostname, username=username, pkey=private_key, port=port)
            return True
        except Exception as e:
            tprint(f"Connection failed: {e}")
            return False
    
    def connect_with_key_string(self, hostname, username, key_string, port=22):
        """Connect using private key as string"""
        try:
            from io import StringIO
            key_file_obj = StringIO(key_string)
            private_key = paramiko.RSAKey.from_private_key_file(key_file_obj)  # type: ignore
            self.client.connect(hostname, username=username, pkey=private_key, port=22)
            return True
        except Exception as e:
            print(f"Connection failed: {e}")
            return False
    
    def run_command(self, command):
        """Run command and return output"""
        stdin, stdout, stderr = self.client.exec_command(command)
        return stdout.read().decode(), stderr.read().decode()
    
    def close(self):
        self.client.close()

class Parser:

    @classmethod
    def parse_bluetoothctl_output(cls, output: str) -> Dict[str, Any]:
        """
        Parse bluetoothctl output and return structured data.
        
        Args:
            output: String containing bluetoothctl device info output
            
        Returns:
            Dictionary containing parsed device information
        """
        lines = output.strip().split('\n')
        device_info = {}
        
        # Parse device MAC and name from first line
        device_match = re.match(r'^\s*Device\s+([\w:]+)\s*\((\w+)\)', lines[0])
        if device_match:
            device_info['MAC'] = device_match.group(1)
            device_info['Address_Type'] = device_match.group(2)
        
        uuids = []
        
        for line in lines[1:]:
            line = line.strip()
            if not line:
                continue
                
            # Check if line contains UUID (special handling needed)
            if line.startswith('UUID:'):
                # Parse UUID lines which have format: UUID: Name (uuid-value)
                uuid_match = re.match(r'UUID:\s+(.+?)\s+\(([\w-]+)\)', line)
                if uuid_match:
                    uuid_name = uuid_match.group(1).strip()
                    uuid_value = uuid_match.group(2)
                    uuids.append({
                        'name': uuid_name,
                        'value': uuid_value
                    })
                continue
            
            # Parse key-value pairs separated by colon
            if ':' in line:
                key, value = line.split(':', 1)
                key = key.strip()
                value = value.strip()
                
                # Convert boolean strings to actual booleans
                if value.lower() in ['yes', 'no']:
                    value = value.lower() == 'yes'
                
                device_info[key] = value
        
        # Add UUIDs as a list in the device info
        if uuids:
            device_info['UUIDs'] = uuids
        
        return device_info

class BlueCon:

    @classmethod
    def main(cls):
        process = subprocess.Popen(["bluetoothctl"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)#, creationflags=subprocess.CREATE_NEW_CONSOLE)

        commands = [
            "select 10:08:B1:B3:29:A2",
            "power on",
            "pairable on",
            "agent on",
            "default-agent",
            "connect F4:4E:FD:20:4C:A6",
            "info F4:4E:FD:20:4C:A6",
            "exit"
        ]

        for cmd in commands:
            print(f"→ {cmd}")
            process.stdin.write(cmd + "\n")  # type: ignore
            process.stdin.flush()  # type: ignore

        for line in process.stdout:  # type: ignore
            print(line.strip())

    @classmethod
    def remote(cls, hostname = "222.222.222.5", username = "root", key_file=r"C:\msys64\home\LICFACE\.ssh\id_rsa", port = 22):
        SUCCESS = False
        outputs = ""
        ssh_mgr = SSHKeyManager()
        if ssh_mgr.connect_with_key_file(hostname, username, key_file, port):
            commands = [
                "select 10:08:B1:B3:29:A2",
                "power on",
                "pairable on",
                "agent on",
                "default-agent",
                "connect F4:4E:FD:20:4C:A6",
                "info F4:4E:FD:20:4C:A6",
                "exit"
            ]

            for command in commands:
                logger.debug(f"command: {command}")
                out, err = ssh_mgr.run_command(f"bluetoothctl {command}")
                if 'Connected: yes' in out.strip():
                    SUCCESS = True
                    outputs = Parser.parse_bluetoothctl_output(out)
                    logger.notice(f"outputs: {outputs}")
                if out: print(f"bluecon: {out.strip()}")
                if err: logger.error(err.strip(), show=True)
            ssh_mgr.close()

        if SUCCESS:
            # print("SUCCESS ...")
            file_mp3 = os.path.join(os.path.dirname(os.path.realpath(__file__)), "nokie_e1200_connected.mp3")
            playsound(file_mp3, block=False)

    @classmethod
    def usage(cls):
        parser = argparse.ArgumentParser(prog='bluecon', formatter_class=CustomRichHelpFormatter)
        parser.add_argument('-r', '--remote', help="Remotetly", action='store_true')
        parser.add_argument('-H', '--hostname', help="Remote ssh hostname", default="222.222.222.5")
        parser.add_argument('-U', '--username', help="Remote ssh username", default="root")
        parser.add_argument('-P', '--port', help='Remote ssh port', default=22, type=int)
        parser.add_argument('-K', '--key', help='SSH Key file full path', default=r"C:\msys64\home\LICFACE\.ssh\id_rsa")
        parser.add_argument('--debug', help="Debugging process", action='store_true')

        if len(sys.argv) == 1:
            parser.print_help()
            cls.main()
            sys.exit(1)

        args = parser.parse_args()
        if args.remote:
            cls.remote(args.hostname, args.username, args.key, args.port)
        else:
            parser.print_help()
            return

if __name__ == '__main__':
    BlueCon.usage()












