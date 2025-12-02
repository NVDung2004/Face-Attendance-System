"""Test Vietnamese TTS for attendance machine"""
import pyttsx3

def test_vietnamese_tts():
    print("=" * 60)
    print("🎤 KIỂM TRA GIỌNG NÓI TIẾNG VIỆT")
    print("=" * 60)
    
    try:
        # Khởi tạo engine
        engine = pyttsx3.init()
        
        # Lấy danh sách giọng
        voices = engine.getProperty('voices')
        
        print(f"\n📋 Tìm thấy {len(voices)} giọng nói:")
        print("-" * 60)
        
        vietnamese_voices = []
        
        for i, voice in enumerate(voices):
            print(f"\n[{i}] {voice.name}")
            
            # Kiểm tra có phải giọng Việt không
            name_lower = voice.name.lower()
            if any(kw in name_lower for kw in ['viet', 'an', 'linh', 'minh']):
                print("    ✅ ĐÂY LÀ GIỌNG TIẾNG VIỆT")
                vietnamese_voices.append(voice)
        
        print("\n" + "=" * 60)
        
        if vietnamese_voices:
            # Test giọng Việt đầu tiên
            voice = vietnamese_voices[0]
            print(f"\n🎯 Đang test giọng: {voice.name}")
            
            engine.setProperty('voice', voice.id)
            engine.setProperty('rate', 150)
            engine.setProperty('volume', 1.0)
            
            # Test các câu thông báo máy chấm công
            test_phrases = [
                "Xin chào",
                "Nhìn thẳng vào camera",
                "Xoay mặt sang trái",
                "Xoay mặt sang phải",
                "Đứng yên",
                "Chụp thành công",
                "Chấm công thành công"
            ]
            
            print("\n🔊 Phát các câu thông báo:")
            for phrase in test_phrases:
                print(f"   → {phrase}")
                engine.say(phrase)
                engine.runAndWait()
            
            print("\n✅ HOÀN TẤT! Giọng Việt hoạt động tốt.")
            print(f"✅ Máy chấm công sẽ dùng giọng: {voice.name}")
            return True
            
        else:
            print("\n❌ KHÔNG TÌM THẤY GIỌNG TIẾNG VIỆT")
            print("\n💡 Hướng dẫn cài đặt:")
            print("   1. Mở Settings (Win + I)")
            print("   2. Time & Language > Speech")
            print("   3. Add 'Vietnamese (Vietnam)' voice")
            print("   4. Chạy lại test này sau khi cài xong")
            return False
            
    except Exception as e:
        print(f"\n❌ LỖI: {e}")
        print("\n💡 Cài đặt thư viện:")
        print("   pip install pyttsx3")
        return False

if __name__ == "__main__":
    test_vietnamese_tts()