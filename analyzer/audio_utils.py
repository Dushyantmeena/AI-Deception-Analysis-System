try:
    import librosa
    import numpy as np
    LIBROSA_AVAILABLE = True
except ImportError:
    LIBROSA_AVAILABLE = False

def analyze_vocal_stress(audio_file_path):
    if not LIBROSA_AVAILABLE:
        # Simulate audio stress
        return "Medium", 50
        
    try:
        # Load audio file (librosa supports standard formats like webm/wav via soundfile/audioread)
        y, sr = librosa.load(audio_file_path, sr=None)
        
        # Extract features
        # 1. RMS Energy (Volume/Loudness)
        rms = librosa.feature.rms(y=y)
        mean_rms = np.mean(rms)
        
        # 2. Pitch (Fundamental Frequency)
        # Using pyin for pitch tracking
        f0, voiced_flag, voiced_probs = librosa.pyin(
            y, 
            fmin=librosa.note_to_hz('C2'), 
            fmax=librosa.note_to_hz('C7')
        )
        
        # Calculate pitch variation (standard deviation)
        # We ignore NaNs (unvoiced frames)
        f0_clean = f0[~np.isnan(f0)]
        pitch_variation = np.std(f0_clean) if len(f0_clean) > 0 else 0
        
        # Heuristics for stress:
        # Higher pitch variation and higher energy often correlate with stress/arousal
        # These thresholds are for educational simulation purposes.
        stress_score = 0
        
        if pitch_variation > 40:
            stress_score += 50
        elif pitch_variation > 20:
            stress_score += 20
            
        if mean_rms > 0.05:
            stress_score += 50
        elif mean_rms > 0.02:
            stress_score += 20
            
        if stress_score >= 70:
            return "High", stress_score
        elif stress_score >= 40:
            return "Medium", stress_score
        else:
            return "Low", stress_score
            
    except Exception as e:
        print(f"Error processing audio: {e}")
        # Fallback simulation
        return "Medium", 50
