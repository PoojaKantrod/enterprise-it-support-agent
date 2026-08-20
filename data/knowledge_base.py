"""
Knowledge base documents — simulates an enterprise IT knowledge base.
In production this would load from Confluence, SharePoint, ServiceNow KB, etc.
"""

IT_DOCUMENTS = [
    {
        "id": "KB001",
        "title": "VPN Connection Issues",
        "category": "Network",
        "content": """
        VPN Connection Troubleshooting Guide
        
        Common Issues and Solutions:
        
        1. VPN Client Not Connecting
           - Ensure you are connected to the internet before launching VPN
           - Check that your VPN credentials are correct (use your corporate email and password)
           - Try restarting the VPN client application
           - Clear VPN cache: Settings > Advanced > Clear Cache
           - If on Windows: Run as Administrator
        
        2. VPN Connected but Cannot Access Resources
           - Disconnect and reconnect VPN
           - Flush DNS: Run 'ipconfig /flushdns' (Windows) or 'sudo dscacheutil -flushcache' (Mac)
           - Check if split tunneling is configured correctly with IT
           - Verify your VPN profile is up to date
        
        3. VPN Certificate Expired
           - Download new certificate from IT Portal: https://itportal.company.com/vpn-cert
           - Import certificate: VPN Client > Settings > Certificates > Import
           - Contact IT if certificate renewal fails
        
        4. Slow VPN Performance
           - Try a different VPN gateway (US-East, US-West, EU)
           - Close bandwidth-heavy applications
           - Use wired connection instead of WiFi
        
        Escalation: If issues persist after following steps above, create an incident ticket.
        Priority: P3 (standard) | P2 if business-critical access blocked
        """,
        "tags": ["vpn", "network", "connectivity", "certificate", "remote access"]
    },
    {
        "id": "KB002",
        "title": "Password Reset and Account Lockout",
        "category": "Identity & Access",
        "content": """
        Password Reset and Account Lockout Resolution
        
        Self-Service Password Reset:
        1. Go to https://password.company.com
        2. Enter your corporate email
        3. Choose verification method: Mobile authenticator or backup email
        4. Follow prompts to reset password
        
        Password Requirements:
        - Minimum 12 characters
        - Must include: uppercase, lowercase, number, special character
        - Cannot reuse last 12 passwords
        - Expires every 90 days
        
        Account Locked Out:
        - Accounts lock after 5 failed login attempts
        - Wait 30 minutes for automatic unlock OR
        - Use self-service unlock at https://password.company.com/unlock
        - If self-service fails, contact IT Helpdesk
        
        Multi-Factor Authentication (MFA) Issues:
        - Lost authenticator device: Contact IT immediately for emergency access
        - MFA not receiving codes: Check phone signal, try backup codes
        - New phone setup: https://mfa.company.com/setup
        
        Escalation: MFA lockouts require immediate escalation to IT Security team.
        Priority: P2 for executives | P3 for standard users
        """,
        "tags": ["password", "account", "locked", "mfa", "authentication", "login"]
    },
    {
        "id": "KB003",
        "title": "Laptop and Hardware Issues",
        "category": "Hardware",
        "content": """
        Laptop and Hardware Troubleshooting
        
        Laptop Won't Turn On:
        1. Hold power button 10 seconds to force shutdown, then restart
        2. Check power adapter connection
        3. Try different power outlet
        4. Remove external peripherals and retry
        5. If still unresponsive: escalate for hardware replacement
        
        Slow Performance:
        1. Restart the laptop (do not just sleep/wake)
        2. Close unused applications and browser tabs
        3. Check disk space: must have >10% free
        4. Run disk cleanup: Settings > Storage > Cleanup
        5. Check for pending Windows/macOS updates
        6. If persistent: run diagnostics via IT Portal app
        
        Screen Issues:
        - Black screen: Try Fn + F8 to toggle display
        - External monitor not detected: Check cable, try different port
        - Resolution issues: Right-click desktop > Display Settings
        
        Keyboard/Mouse Not Working:
        - Bluetooth: Re-pair device via Bluetooth settings
        - USB: Try different USB port
        - Built-in keyboard: Restart laptop
        
        Hardware Replacement:
        - Laptops are replaced on 4-year cycle
        - Accidental damage: Submit insurance claim via HR Portal
        - Submit hardware request: IT Portal > Hardware > New Request
        
        Escalation: Physical damage or complete hardware failure requires onsite support.
        Priority: P2 if laptop is primary work device
        """,
        "tags": ["laptop", "hardware", "slow", "screen", "keyboard", "performance"]
    },
    {
        "id": "KB004",
        "title": "Microsoft 365 and Email Issues",
        "category": "Productivity",
        "content": """
        Microsoft 365 (Office) and Email Troubleshooting
        
        Outlook Not Syncing / Email Delays:
        1. Check internet connection
        2. Click Send/Receive All Folders (F9)
        3. Check Outbox for stuck emails
        4. Restart Outlook
        5. Clear Outlook cache: Close Outlook, delete %localappdata%\\Microsoft\\Outlook\\*.ost
        
        Teams Issues:
        - Not loading: Clear Teams cache: %appdata%\\Microsoft\\Teams
        - Audio/video in meetings: Check device settings in Teams > Settings > Devices
        - Cannot join meetings: Check if Teams is updated
        
        OneDrive Sync Issues:
        1. Click OneDrive icon in taskbar
        2. Check for sync errors (red X icons)
        3. Pause and resume sync
        4. If files stuck: Right-click file > Always keep on this device
        
        License Issues (App showing unlicensed):
        1. Sign out of Office: File > Account > Sign Out
        2. Sign back in with corporate credentials
        3. If issue persists: IT needs to reassign license
        
        SharePoint Access Denied:
        - Request access through site owner
        - IT cannot grant SharePoint permissions directly
        - Contact site owner or your manager
        
        Escalation: License issues and persistent sync failures require IT intervention.
        Priority: P3 standard | P2 if blocking communication
        """,
        "tags": ["outlook", "email", "teams", "office", "onedrive", "sharepoint", "microsoft"]
    },
    {
        "id": "KB005",
        "title": "Software Installation and Application Access",
        "category": "Software",
        "content": """
        Software Installation and Application Access
        
        Requesting New Software:
        1. Submit request: IT Portal > Software > New Request
        2. Include business justification
        3. Manager approval required for licensed software
        4. Standard approval time: 2-3 business days
        5. Approved software available via Software Center
        
        Installing from Software Center:
        1. Open Software Center (search in Start menu)
        2. Browse or search for application
        3. Click Install — no admin rights needed
        4. Installation runs in background
        
        Application Crashing:
        1. Update the application
        2. Restart the application
        3. Repair install: Control Panel > Programs > Repair
        4. Check Windows Event Viewer for error codes
        5. Reinstall if repair fails
        
        Admin Rights Requests:
        - Temporary admin rights available for specific tasks
        - Submit via IT Portal with justification
        - Max duration: 4 hours
        - Approved by IT Security team
        
        VDI / Virtual Desktop Access:
        - Access: https://vdi.company.com
        - Use corporate credentials
        - Persistent storage in H:// drive
        
        Escalation: Unlicensed software flagged by security will trigger automatic incident.
        Priority: P3 standard requests | P1 if security violation
        """,
        "tags": ["software", "install", "application", "admin", "vdi", "license"]
    },
    {
        "id": "KB006",
        "title": "Network and WiFi Connectivity",
        "category": "Network",
        "content": """
        Network and WiFi Connectivity Issues
        
        Cannot Connect to Corporate WiFi:
        1. Forget and re-add the network
        2. Ensure device certificate is valid (auto-renews every 6 months)
        3. Try corporate guest WiFi as fallback: CorpGuest (password: changes monthly, check IT Portal)
        4. Restart network adapter: Device Manager > Network Adapters > Disable/Enable
        
        Slow Network Speed:
        1. Run speed test: https://speedtest.company.com
        2. Check if VPN is causing slowdown
        3. Move closer to WiFi access point
        4. Use wired ethernet if available
        
        Cannot Access Internal Sites/Resources:
        1. Check VPN is connected
        2. Verify URL is correct
        3. Try in different browser
        4. Check if site is listed in IT Portal outages
        
        Firewall Blocking Applications:
        - Submit firewall exception request via IT Portal
        - Include application name, port, and business justification
        - Review time: 1-2 business days
        
        Network Drive Not Mapping:
        1. Disconnect and reconnect VPN
        2. In File Explorer: Tools > Map Network Drive
        3. Use \\\\fileserver\\username format
        4. Check with IT for correct share path
        
        Escalation: Office-wide outages or complete network failure require immediate P1 escalation.
        Priority: P1 if office-wide | P3 individual
        """,
        "tags": ["network", "wifi", "internet", "connectivity", "firewall", "slow"]
    },
    {
        "id": "KB007",
        "title": "Intune and Mobile Device Management",
        "category": "Mobile",
        "content": """
        Microsoft Intune and Mobile Device Management
        
        Enrolling Your Device in Intune:
        1. Download Company Portal app (iOS App Store / Google Play)
        2. Sign in with corporate credentials
        3. Follow enrollment prompts
        4. Device enrollment takes 5-10 minutes
        5. Required apps will install automatically
        
        Device Compliance Issues:
        - Ensure device OS is up to date
        - Enable device encryption
        - Set a PIN/passcode (minimum 6 digits)
        - Company Portal will show specific compliance issues
        
        Lost or Stolen Device:
        1. Report immediately to IT Security: security@company.com
        2. IT will initiate remote wipe
        3. File police report if stolen
        4. Submit HR form for device replacement
        
        App Not Installing via Company Portal:
        1. Check available storage (>2GB required)
        2. Restart Company Portal app
        3. Unenroll and re-enroll device if issue persists
        
        Personal Device (BYOD) Setup:
        - Only corporate email and approved apps managed
        - Personal data never wiped without notice
        - MDM profile only manages corporate container
        
        Escalation: Lost/stolen devices are P1 — immediate response required.
        Priority: P1 lost/stolen | P3 enrollment issues
        """,
        "tags": ["intune", "mobile", "mdm", "byod", "device", "enrollment", "lost", "stolen"]
    },
    {
        "id": "KB008",
        "title": "Printer and Peripheral Issues",
        "category": "Hardware",
        "content": """
        Printer and Peripheral Device Troubleshooting
        
        Printer Not Found / Cannot Print:
        1. Check printer is powered on and has paper
        2. Reconnect to printer: Settings > Printers > Add Printer
        3. Use printer IP: https://printserver.company.com for list
        4. Clear print queue: Control Panel > Devices > Open Queue > Cancel All
        5. Restart Print Spooler: Services > Print Spooler > Restart
        
        Print Quality Issues:
        - Faded print: Replace toner/ink (submit supply request via IT Portal)
        - Streaks: Clean printer heads via printer settings
        - Paper jam: Follow in-printer guide to clear
        
        Docking Station Issues:
        1. Disconnect and reconnect all cables
        2. Update docking station firmware via IT Portal > Drivers
        3. Try different Thunderbolt/USB-C port
        4. Check power adapter is connected to dock
        
        USB Devices Not Recognized:
        - Try different USB port
        - Check Device Manager for driver errors
        - Some USB devices blocked by security policy (USB storage)
        
        USB Storage Restriction:
        - USB storage drives are blocked by default
        - Request exception: IT Portal > Security > USB Access Request
        - Use OneDrive/SharePoint for file transfer instead
        
        Escalation: Printer fleet issues affecting entire floor require facilities + IT coordination.
        Priority: P3 individual | P2 if no printing available office-wide
        """,
        "tags": ["printer", "printing", "peripheral", "docking station", "usb", "hardware"]
    }
]

ESCALATION_RULES = {
    "P1": {
        "description": "Critical - Business operations severely impacted",
        "examples": ["office-wide outage", "security breach", "lost/stolen device", "complete system failure"],
        "response_time": "15 minutes",
        "queue": "critical-incidents"
    },
    "P2": {
        "description": "High - Individual productivity fully blocked",
        "examples": ["cannot access any systems", "MFA locked out", "laptop completely failed", "executive impacted"],
        "response_time": "2 hours",
        "queue": "high-priority"
    },
    "P3": {
        "description": "Medium - Partial impact, workaround available",
        "examples": ["slow performance", "one app not working", "printer issue", "minor connectivity"],
        "response_time": "8 hours",
        "queue": "standard"
    },
    "P4": {
        "description": "Low - Minor issue or informational",
        "examples": ["how-to questions", "feature requests", "non-urgent access requests"],
        "response_time": "24 hours",
        "queue": "low-priority"
    }
}
