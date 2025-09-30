#!/usr/bin/env python3
"""
Güvenlik Kontrol Scripti
Bu script API keylerinizin güvenli bir şekilde saklandığını kontrol eder.
"""

import os
import re
import sys
from pathlib import Path

def check_env_file():
    """Check if .env file exists and has proper format"""
    env_path = Path('.env')
    
    if not env_path.exists():
        print("❌ .env dosyası bulunamadı!")
        print("   Çözüm: cp env_example.txt .env")
        return False
    
    print("✅ .env dosyası mevcut")
    
    # Check if .env contains real API keys (not example ones)
    with open('.env', 'r') as f:
        content = f.read()
        
        if 'pk_live_your_actual_key_here' in content:
            print("⚠️  .env dosyasında örnek API key bulundu!")
            print("   Gerçek API keylerinizi .env dosyasına girin")
            return False
        
        if 'RECALL_API_KEY=' in content and 'pk_live_your' not in content:
            print("✅ .env dosyasında API key konfigürasyonu mevcut")
            return True
    
    return False

def check_gitignore():
    """Check if .env is properly ignored in .gitignore"""
    gitignore_path = Path('.gitignore')
    
    if not gitignore_path.exists():
        print("❌ .gitignore dosyası bulunamadı!")
        return False
    
    with open('.gitignore', 'r') as f:
        content = f.read()
        
        if '.env' in content:
            print("✅ .env dosyası .gitignore'da ignore edilmiş")
            return True
        else:
            print("❌ .env dosyası .gitignore'da ignore edilmemiş!")
            print("   .gitignore dosyasına '.env' ekleyin")
            return False

def check_hardcoded_keys():
    """Check for hardcoded API keys in Python files"""
    python_files = list(Path('.').glob('*.py'))
    found_keys = []
    
    for py_file in python_files:
        try:
            with open(py_file, 'r') as f:
                content = f.read()
                
                # Look for potential API keys
                patterns = [
                    r'pk_live_[a-zA-Z0-9_]+',
                    r'pk_test_[a-zA-Z0-9_]+',
                    r'api_key\s*=\s*["\'][^"\']+["\']',
                    r'RECALL_API_KEY\s*=\s*["\'][^"\']+["\']'
                ]
                
                for pattern in patterns:
                    matches = re.findall(pattern, content)
                    for match in matches:
                        if 'your_key_here' not in match and 'example' not in match.lower():
                            found_keys.append((py_file.name, match))
        except Exception as e:
            print(f"⚠️  {py_file} dosyası okunamadı: {e}")
    
    if found_keys:
        print("❌ Kodda hardcode edilmiş API keyler bulundu!")
        for file_name, key in found_keys:
            print(f"   {file_name}: {key[:20]}...")
        print("   API keylerinizi .env dosyasına taşıyın")
        return False
    else:
        print("✅ Kodda hardcode edilmiş API key bulunamadı")
        return True

def check_git_status():
    """Check if .env file is tracked by git"""
    try:
        import subprocess
        result = subprocess.run(['git', 'status', '--porcelain'], 
                              capture_output=True, text=True)
        
        if '.env' in result.stdout:
            print("❌ .env dosyası Git tarafından takip ediliyor!")
            print("   Çözüm: git rm --cached .env")
            return False
        else:
            print("✅ .env dosyası Git tarafından takip edilmiyor")
            return True
    except Exception:
        print("⚠️  Git kontrolü yapılamadı (Git yüklü değil veya repo değil)")
        return True

def main():
    """Main security check function"""
    print("🔐 Recall Trading Agent - Güvenlik Kontrolü")
    print("=" * 50)
    
    checks = [
        ("Environment File", check_env_file),
        ("Git Ignore", check_gitignore),
        ("Hardcoded Keys", check_hardcoded_keys),
        ("Git Status", check_git_status)
    ]
    
    passed = 0
    total = len(checks)
    
    for check_name, check_func in checks:
        print(f"\n📋 {check_name} Kontrolü:")
        try:
            if check_func():
                passed += 1
        except Exception as e:
            print(f"❌ {check_name} kontrolü başarısız: {e}")
    
    print("\n" + "=" * 50)
    print(f"📊 Güvenlik Kontrolü Sonucu: {passed}/{total}")
    
    if passed == total:
        print("🎉 Tüm güvenlik kontrolleri başarılı!")
        print("✅ Projeniz güvenli bir şekilde konfigüre edilmiş")
        return 0
    else:
        print("⚠️  Bazı güvenlik sorunları bulundu!")
        print("📖 Detaylı bilgi için SETUP.md dosyasını okuyun")
        return 1

if __name__ == "__main__":
    sys.exit(main())
