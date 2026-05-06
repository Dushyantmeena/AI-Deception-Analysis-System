import json
import os
import tempfile
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .face_utils import analyze_face
from .audio_utils import analyze_vocal_stress

def index(request):
    # Initialize session variables if not present
    if 'face_emotions' not in request.session:
        request.session['face_emotions'] = []
    if 'audio_stress_score' not in request.session:
        request.session['audio_stress_score'] = 0
    return render(request, 'index.html')

def analyze_face_view(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            image_b64 = data.get('image')
            
            if image_b64:
                emotion = analyze_face(image_b64)
                
                # Save to session
                emotions = request.session.get('face_emotions', [])
                emotions.append(emotion)
                # Keep only last 10 for recent average
                request.session['face_emotions'] = emotions[-10:]
                
                return JsonResponse({'status': 'success', 'emotion': emotion})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
            
    return JsonResponse({'status': 'invalid method'}, status=405)

def analyze_audio_view(request):
    if request.method == 'POST':
        try:
            audio_file = request.FILES.get('audio')
            if audio_file:
                # Save to temporary file for librosa to read
                with tempfile.NamedTemporaryFile(delete=False, suffix='.webm') as tmp:
                    for chunk in audio_file.chunks():
                        tmp.write(chunk)
                    tmp_path = tmp.name
                
                # Analyze
                stress_level, stress_score = analyze_vocal_stress(tmp_path)
                
                # Cleanup
                os.unlink(tmp_path)
                
                # Save to session
                request.session['audio_stress_score'] = stress_score
                request.session['audio_stress_level'] = stress_level
                
                return JsonResponse({
                    'status': 'success', 
                    'stress_level': stress_level,
                    'stress_score': stress_score
                })
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
            
    return JsonResponse({'status': 'invalid method'}, status=405)

def get_result(request):
    # Calculate combined score
    emotions = request.session.get('face_emotions', [])
    audio_stress_score = request.session.get('audio_stress_score', 0)
    audio_stress_level = request.session.get('audio_stress_level', 'Low')
    
    # Face stress logic: percentage of non-neutral/happy emotions
    stressful_emotions = [e for e in emotions if e in ['Stress', 'Fear']]
    face_stress_percent = (len(stressful_emotions) / len(emotions) * 100) if emotions else 0
    
    # Combine (weighting audio 60% and face 40%)
    combined_stress_score = (audio_stress_score * 0.6) + (face_stress_percent * 0.4)
    
    # Confidence score is inverse of stress score
    confidence_score = max(0, min(100, 100 - combined_stress_score))
    
    # Determine overall stress level
    if combined_stress_score > 60:
        overall_stress = "High"
    elif combined_stress_score > 30:
        overall_stress = "Medium"
    else:
        overall_stress = "Low"
        
    return JsonResponse({
        'confidence_score': round(confidence_score),
        'stress_level': overall_stress,
        'face_stress_percent': round(face_stress_percent),
        'audio_stress_score': round(audio_stress_score)
    })
