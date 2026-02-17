import subprocess
import logging
import sys

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ActiveResponse:
    """
    Active Defense Module for Windows.
    Interacts with Windows Defender Firewall via 'netsh' to block malicious IPs.
    Requires Administrator privileges.
    """
    
    WHITELIST = ["127.0.0.1", "localhost", "0.0.0.0", "::1"]

    @staticmethod
    def block_ip(ip_address: str):
        """
        Adds a Windows Firewall rule to BLOCK all traffic from the specified IP.
        """
        if ip_address in ActiveResponse.WHITELIST:
            logger.warning(f"⚠️ Safety Protocol: Attempt to block whitelisted IP {ip_address} ignored.")
            return False

        rule_name = f"Block_Malicious_IP_{ip_address}"
        
        # Command to add block rule
        # netsh advfirewall firewall add rule name="Block_IP_x.x.x.x" dir=in action=block remoteip=x.x.x.x
        command = [
            "netsh", "advfirewall", "firewall", "add", "rule",
            f"name={rule_name}",
            "dir=in",
            "action=block",
            f"remoteip={ip_address}"
        ]
        
        try:
            # Check if rule already exists to avoid duplication errors
            check_cmd = ["netsh", "advfirewall", "firewall", "show", "rule", f"name={rule_name}"]
            exists = subprocess.run(check_cmd, capture_output=True, text=True)
            
            if "No rules match" not in exists.stdout:
                logger.info(f"ℹ️ IP {ip_address} is already blocked.")
                return True

            # Execute Block
            result = subprocess.run(command, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info(f"🚫 BLOCKED IP: {ip_address} successfully via Windows Firewall.")
                return True
            else:
                logger.error(f"❌ Failed to block IP {ip_address}: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Critical Error in Active Defense: {e}")
            return False

    @staticmethod
    def unblock_ip(ip_address: str):
        """
        Removes the Windows Firewall rule for the specified IP.
        """
        rule_name = f"Block_Malicious_IP_{ip_address}"
        
        command = [
            "netsh", "advfirewall", "firewall", "delete", "rule",
            f"name={rule_name}"
        ]
        
        try:
            result = subprocess.run(command, capture_output=True, text=True)
            if result.returncode == 0:
                logger.info(f"✅ UNBLOCKED IP: {ip_address}")
                return True
            else:
                logger.warning(f"⚠️ Could not unblock {ip_address} (Rule might not exist).")
                return False
        except Exception as e:
            logger.error(f"❌ Error unblocking IP: {e}")
            return False

if __name__ == "__main__":
    # Test (Run as Admin to verify)
    if len(sys.argv) > 1:
        test_ip = sys.argv[1]
        print(f"Testing Active Defense on {test_ip}...")
        ActiveResponse.block_ip(test_ip)
