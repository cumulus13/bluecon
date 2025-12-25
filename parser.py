import re
from typing import Dict, List, Any

def parse_bluetoothctl_output(output: str) -> Dict[str, Any]:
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

def parse_multiple_devices(output: str) -> List[Dict[str, Any]]:
    """
    Parse output that may contain multiple devices.
    
    Args:
        output: String containing bluetoothctl output with multiple devices
        
    Returns:
        List of dictionaries containing parsed device information
    """
    # Split by device entries (each device starts with "Device")
    device_blocks = []
    current_block = []
    
    for line in output.strip().split('\n'):
        if line.strip().startswith('Device') and current_block:
            device_blocks.append('\n'.join(current_block))
            current_block = [line]
        else:
            current_block.append(line)
    
    if current_block:
        device_blocks.append('\n'.join(current_block))
    
    # Parse each device block
    devices = []
    for block in device_blocks:
        if block.strip():  # Skip empty blocks
            devices.append(parse_bluetoothctl_output(block))
    
    return devices

# Example usage
if __name__ == "__main__":
    sample_output = """    Device F4:4E:FD:20:4C:A6 (public)
        Name: Nokia E1200 ANC
        Alias: Nokia E1200 ANC
        Class: 0x00240404 (2360324)
        Icon: audio-headset
        Paired: yes
        Bonded: yes
        Trusted: yes
        Blocked: no
        Connected: yes
        LegacyPairing: no
        UUID: Serial Port               (00001101-0000-1000-8000-00805f9b34fb)
        UUID: Audio Sink                (0000110b-0000-1000-8000-00805f9b34fb)
        UUID: A/V Remote Control Target (0000110c-0000-1000-8000-00805f9b34fb)
        UUID: Advanced Audio Distribu.. (0000110d-0000-1000-8000-00805f9b34fb)
        UUID: A/V Remote Control        (0000110e-0000-1000-8000-00805f9b34fb)
        UUID: Handsfree                 (0000111e-0000-1000-8000-00805f9b34fb)
        UUID: PnP Information           (00001200-0000-1000-8000-00805f9b34fb)
        Modalias: bluetooth:v03E0p300Ad0100"""
    
    # Parse single device
    device_info = parse_bluetoothctl_output(sample_output)
    print("Single device parsing:")
    for key, value in device_info.items():
        if key != 'UUIDs':
            print(f"{key}: {value}")
    print("\nUUIDs:")
    for uuid in device_info.get('UUIDs', []):
        print(f"  {uuid['name']}: {uuid['value']}")
    
    # For multiple devices (if you have that kind of output)
    print("\n" + "="*50)
    print("For multiple devices, use parse_multiple_devices()")
    
    # Test with additional possible fields
    test_output = sample_output + "\n        RSSI: -45\n        TxPower: 4"
    device_with_extras = parse_bluetoothctl_output(test_output)
    print("\nDevice with additional fields:")
    print(f"RSSI: {device_with_extras.get('RSSI')}")
    print(f"TxPower: {device_with_extras.get('TxPower')}")