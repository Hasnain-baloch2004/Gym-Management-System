#!/usr/bin/env python3
"""
Gym Manager Installation Script
Creates desktop shortcuts and installs the system for easy use.
"""
import os
import sys
from pathlib import Path
import subprocess

def create_desktop_shortcut():
    """Create desktop shortcut for Gym Manager"""
    try:
        # Get the script directory
        script_dir = Path(__file__).parent
        app_dir = script_dir.parent
        
        # Desktop shortcut content for Windows
        shortcut_content = f"""[Desktop Entry]
Name=Gym Manager
Comment=Professional Gym Management System
Exec=python "{app_dir}/scripts/start_gym_manager.py"
Icon={app_dir}/scripts/gym_icon.ico
Terminal=false
Type=Application
Categories=Office;
"""
        
        # Create desktop shortcut for Linux
        desktop_path = Path.home() / "Desktop" / "GymManager.desktop"
        if not desktop_path.parent.exists():
            desktop_path.parent.mkdir(parents=True, exist_ok=True)
            
        with open(desktop_path, 'w') as f:
            f.write(shortcut_content)
        
        # Make it executable
        desktop_path.chmod(0o755)
        
        print(f"✅ Desktop shortcut created: {desktop_path}")
        return True
        
    except Exception as e:
        print(f"⚠️ Could not create desktop shortcut: {e}")
        return False

def create_windows_batch():
    """Create Windows batch file for easy startup"""
    try:
        script_dir = Path(__file__).parent
        batch_path = script_dir / "StartGymManager.bat"
        
        batch_content = """@echo off
title Gym Manager - Professional Gym Management System

echo.
echo ==========================================
echo    PROFESSIONAL GYM MANAGEMENT SYSTEM
echo              Starting...
echo ==========================================
echo.

REM Change to script directory
cd /d "%~dp0"

REM Run the startup script
python start_gym_manager.py

echo.
echo ==========================================
echo    Gym Manager is now ready to use!
echo      Your browser should open shortly
echo ==========================================
echo.

REM Keep window open
pause
"""
        
        with open(batch_path, 'w') as f:
            f.write(batch_content)
            
        print(f"✅ Windows batch file created: {batch_path}")
        return True
        
    except Exception as e:
        print(f"⚠️ Could not create batch file: {e}")
        return False

def create_quick_start_guide():
    """Create a simple quick start guide"""
    try:
        script_dir = Path(__file__).parent
        guide_path = script_dir.parent / "QUICK_START.md"
        
        guide_content = """# 🏋️ Gym Manager - Quick Start Guide

## 🚀 Starting the System

### Method 1: Desktop Shortcut (Recommended)
1. **Double-click** the "Gym Manager" icon on your desktop
2. **Wait** for the system to start (30-60 seconds)
3. **Browser opens automatically** - You're ready to use!

### Method 2: Manual Start
1. Open **Command Prompt** or **Terminal**
2. Navigate to the gym manager folder  
3. Run: `python scripts/start_gym_manager.py`
4. Open the URL shown in your browser

## 📋 Daily Tasks

### ✅ Adding a New Client
1. Click **"Add Client"** button
2. Fill in: Name, Phone, Join Date, Monthly Fee
3. Click **"Add Client"** to save

### 💰 Recording a Payment  
1. Find client (use search if needed)
2. Click **"Record Payment"** 
3. Confirm month/year and amount
4. Click **"Record Payment"**

### 👀 Checking Client Status
- **Green Badge** = Paid this month (Active)
- **Yellow Badge** = Need to pay this month (Due) 
- **Red Badge** = Haven't paid for 2+ months (Inactive)

### 🔍 Finding Clients
- Use the **search box** to find by name or phone
- Use **tabs** to filter by status (All/Active/Due/Inactive)

## 💾 Data & Backup

- **Data is saved automatically** after every action
- **Backup**: Copy the entire gym manager folder regularly
- **Data location**: Stored locally on your computer

## 🆘 Need Help?

- **System won't start?** Run the startup script again
- **Browser won't open?** Manually go to the URL shown
- **Missing clients?** Check if backend is running properly

## 📞 Quick Reference

**Tab Navigation:**
- Dashboard = Overview & statistics
- All Clients = Complete client list  
- Active = Clients who paid this month
- Due = Clients who need to pay
- Inactive = Clients 2+ months behind

**Quick Actions:**
- Add Client = Register new member
- Record Payment = Process monthly fee
- Search = Find by name or phone

---
**💡 Pro Tip:** Keep this guide handy for your reception desk!
"""
        
        with open(guide_path, 'w') as f:
            f.write(guide_content)
            
        print(f"✅ Quick start guide created: {guide_path}")
        return True
        
    except Exception as e:
        print(f"⚠️ Could not create quick start guide: {e}")
        return False

def check_dependencies():
    """Check if required dependencies are installed"""
    try:
        import requests
        import pymongo
        import fastapi
        print("✅ All required Python packages are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing Python package: {e}")
        print("Please install required packages:")
        print("pip install -r backend/requirements.txt")
        return False

def main():
    """Main installation process"""
    print("""
🏋️‍♂️ ═══════════════════════════════════════════════════════════════════
    
                    GYM MANAGER INSTALLATION
                        Setting up your system...
    
═══════════════════════════════════════════════════════════════════ 🏋️‍♀️
    """)
    
    success_count = 0
    total_tasks = 4
    
    # Check dependencies
    print("🔍 Checking system dependencies...")
    if check_dependencies():
        success_count += 1
    
    # Create desktop shortcut
    print("🖥️ Creating desktop shortcut...")
    if create_desktop_shortcut():
        success_count += 1
    
    # Create Windows batch file
    print("📁 Creating Windows startup file...")
    if create_windows_batch():
        success_count += 1
    
    # Create quick start guide
    print("📋 Creating quick start guide...")
    if create_quick_start_guide():
        success_count += 1
    
    # Summary
    print(f"""
🎉 INSTALLATION COMPLETE!

📊 Setup Summary:
   Tasks Completed: {success_count}/{total_tasks}
   Status: {'✅ READY TO USE' if success_count >= 3 else '⚠️ PARTIAL SETUP'}

🚀 How to Start:
   1. Double-click "Gym Manager" on desktop, OR
   2. Run: python scripts/start_gym_manager.py

📚 Documentation:
   • README.md - Complete documentation  
   • QUICK_START.md - Daily usage guide

💡 Next Steps:
   1. Start the system using desktop shortcut
   2. Add your first client 
   3. Test recording a payment
   4. Backup the installation folder

🆘 Support:
   Check README.md for troubleshooting help

═══════════════════════════════════════════════════════════════════
          PROFESSIONAL GYM MANAGEMENT SYSTEM READY! 🏆
═══════════════════════════════════════════════════════════════════
    """)

if __name__ == "__main__":
    main()