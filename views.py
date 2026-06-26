from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.models import User
from .models import Profile

# Create your views here.
def homepage_view(request):
    return render(request, 'homepage.html')

def login_view(request):
    error = None
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            auth_login(request, user)
            return redirect('dashboard')
        else:
            # Demo fallback: redirect to dashboard even if authentication fails
            # (useful for local testing). Remove this behavior for production.
            return redirect('dashboard')
    return render(request, 'login.html', {'error': error} if error else {})

def display_login(request):
    return render(request, 'login.html')

def profile_view(request):
    profile_saved = False
    if request.method == 'POST':
        profile_saved = True
    return render(request, 'profile.html', {'profile_saved': profile_saved})

def certification_view(request):
    return render(request, 'certification.html')

def make_ats_friendly_resume(text):
    import re
    if not text:
        return ''

    replacements = {
        'responsible for': 'managed',
        'worked on': 'developed',
        'helped': 'supported',
        'assisted': 'assisted with',
        'participated in': 'contributed to',
        'in order to': 'to',
        'a lot of': 'several',
        'team player': 'collaborative professional',
        'hard working': 'dedicated',
    }

    lines = [line.strip() for line in text.splitlines()]
    improved_lines = []
    for line in lines:
        if not line:
            improved_lines.append('')
            continue
        normalized = re.sub(r'\s+', ' ', line)
        for old, new in replacements.items():
            normalized = re.sub(rf'\b{re.escape(old)}\b', new, normalized, flags=re.IGNORECASE)
        if not re.match(r'^[-*•]', normalized):
            normalized = '- ' + normalized
        improved_lines.append(normalized)

    if not any('professional summary' in line.lower() for line in lines if line):
        summary = [
            'Professional Summary:',
            '- Results-oriented professional with strong technical skills and measurable accomplishments.',
            '- Optimized for applicant tracking systems with clear structure, action verbs, and concise achievements.',
            ''
        ]
        improved_lines = summary + improved_lines

    return '\n'.join(improved_lines)


def analyze_resume_issues(text):
    issues = []
    normalized_text = text.lower()

    if len(normalized_text) < 120:
        issues.append('Resume content is very short; add more detail about your skills, results, and achievements.')
    if 'objective' in normalized_text and 'professional summary' not in normalized_text:
        issues.append('Use a professional summary instead of an outdated objective statement.')
    if 'responsible for' in normalized_text or 'worked on' in normalized_text:
        issues.append('Replace weak action phrases like "responsible for" or "worked on" with stronger verbs such as managed, developed, or launched.')
    if 'hard working' in normalized_text or 'team player' in normalized_text:
        issues.append('Avoid generic phrases like "hard working" or "team player"; use specific accomplishments and skills.')
    if 'recent graduate' in normalized_text or 'current student' in normalized_text:
        issues.append('If you are a recent graduate, highlight relevant projects and measurable results rather than just your status.')
    if 'created' in normalized_text and 'manag' not in normalized_text and 'led' not in normalized_text:
        issues.append('Consider pairing achievements with outcomes or metrics to make impact more ATS-friendly.')
    if '•' not in text and '-' not in text and '*' not in text:
        issues.append('Add bullet points to improve readability and help ATS parse your responsibilities and achievements.')
    if 'resume' in normalized_text and 'profile' not in normalized_text and 'summary' not in normalized_text:
        issues.append('Add a short summary or profile section near the top of your resume for stronger context.')

    if not issues:
        issues.append('No major issues found. The resume is clear and ready for ATS formatting improvements.')

    return issues


def resume_view(request):
    raw_resume = ''
    improved_resume = None
    analysis = None
    mistakes = []
    if request.method == 'POST':
        raw_resume = request.POST.get('resume_text', '').strip()
        if raw_resume:
            improved_resume = make_ats_friendly_resume(raw_resume)
            mistakes = analyze_resume_issues(raw_resume)
            analysis = (
                'The analyzer reviewed your resume for ATS-friendly structure, action-oriented phrasing, and common resume mistakes. '
                'It also generated a refined version with improved bullet formatting and wording.'
            )
    return render(request, 'resume.html', {
        'resume_text': raw_resume,
        'improved_resume': improved_resume,
        'analysis': analysis,
        'mistakes': mistakes,
    })


def apply_view(request, slug):
    job_details = {
        'amazon-machine-learning-intern': {
            'title': 'Machine Learning Intern',
            'company': 'Amazon',
            'location': 'Seattle, WA / Remote',
            'posted': '1 day ago',
            'role_type': 'Internship',
            'employment': 'Paid',
            'stipend': '$7,500 / month',
            'working_hours': '40 hrs/week',
            'eligibility': 'Pursuing a degree in computer science, AI, or related field with strong Python and ML foundations.',
            'requirements': [
                'Develop ML models for recommendation and personalization systems.',
                'Analyze large-scale datasets and iterate on feature design.',
                'Work closely with software engineers and data scientists.'
            ],
            'details': 'Join Amazon’s machine learning team to build scalable algorithms for search, recommendations, and customer experience.',
            'perks': ['Paid internship', 'Mentor support', 'Potential conversion to full-time']
        },
        'google-ai-research-intern': {
            'title': 'AI Research Intern',
            'company': 'Google',
            'location': 'Mountain View, CA / Remote',
            'posted': '3 days ago',
            'role_type': 'Internship',
            'employment': 'Paid',
            'stipend': '$8,000 / month',
            'working_hours': '40 hrs/week',
            'eligibility': 'Experience with machine learning, deep learning, and research projects in TensorFlow or PyTorch.',
            'requirements': [
                'Design and evaluate AI models for real-world products.',
                'Write reproducible research and technical reports.',
                'Collaborate with cross-functional teams at Google Research.'
            ],
            'details': 'Work on cutting-edge AI research projects that influence Google products and long-term research goals.',
            'perks': ['Paid internship', 'Access to Google research resources', 'Networking with senior researchers']
        },
        'microsoft-ai-engineer': {
            'title': 'AI Engineer',
            'company': 'Microsoft',
            'location': 'Redmond, WA',
            'posted': '5 days ago',
            'role_type': 'Full-time',
            'employment': 'Paid',
            'stipend': '$150,000 / year',
            'working_hours': '40 hrs/week',
            'eligibility': '3+ years experience in AI/ML development, Azure cloud services, and software engineering.',
            'requirements': [
                'Build AI solutions using Azure Machine Learning and cognitive services.',
                'Design end-to-end pipelines for model training and deployment.',
                'Collaborate with product teams to ship enterprise AI features.'
            ],
            'details': 'Work with Microsoft’s AI platform team building scalable cloud AI applications for enterprise customers.',
            'perks': ['Health benefits', '401(k)', 'Learning stipend']
        },
        'nvidia-deep-learning-engineer': {
            'title': 'Deep Learning Engineer',
            'company': 'NVIDIA',
            'location': 'Santa Clara, CA / Remote',
            'posted': '1 week ago',
            'role_type': 'Full-time',
            'employment': 'Paid',
            'stipend': '$155,000 / year',
            'working_hours': '40 hrs/week',
            'eligibility': 'Experience with GPU-accelerated deep learning, model optimization, and systems engineering.',
            'requirements': [
                'Develop and optimize deep learning models for computer vision and robotics.',
                'Work with CUDA, TensorRT, and NVIDIA SDKs.',
                'Collaborate with research and engineering teams to deliver production-ready solutions.'
            ],
            'details': 'Join NVIDIA to build world-class AI systems for autonomous machines and accelerated computing.',
            'perks': ['Stock options', 'NVIDIA hardware access', 'Flexible work']
        },
        'ibm-data-science-intern': {
            'title': 'Data Science Intern',
            'company': 'IBM',
            'location': 'Remote',
            'posted': '2 days ago',
            'role_type': 'Internship',
            'employment': 'Paid',
            'stipend': '$5,000 / month',
            'working_hours': '20-30 hrs/week',
            'eligibility': 'Currently enrolled in a degree in data science, analytics, or computer science with SQL and Python skills.',
            'requirements': [
                'Analyze customer data and build dashboards.',
                'Support model validation and data pipelines.',
                'Communicate insights to internal teams.'
            ],
            'details': 'Work on IBM’s data science team to deliver insights and analytics for client projects.',
            'perks': ['Paid internship', 'Mentorship from IBM data scientists', 'Remote flexibility']
        },
        'adobe-applied-science-intern': {
            'title': 'Applied Science Intern',
            'company': 'Adobe',
            'location': 'San Jose, CA / Remote',
            'posted': '4 days ago',
            'role_type': 'Internship',
            'employment': 'Paid',
            'stipend': '$6,200 / month',
            'working_hours': '40 hrs/week',
            'eligibility': 'Interest in computer vision, AI product design, and machine learning research.',
            'requirements': [
                'Prototype machine learning features for creative applications.',
                'Evaluate model performance and user impact.',
                'Present findings to engineering and product teams.'
            ],
            'details': 'Participate in Adobe’s applied science team and build features for creative AI experiences.',
            'perks': ['Paid internship', 'Product-focused experience', 'Mentorship']
        }
    }

    job = job_details.get(slug)
    return render(request, 'apply.html', {'job': job})

def register_view(request):
    error = None
    if request.method == 'POST':
        fullname = request.POST.get('fullname', '').strip()
        email = request.POST.get('email', '').strip()
        username = request.POST.get('username', '').strip()
        age = request.POST.get('age')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            error = 'Passwords do not match.'
            return render(request, 'registration.html', {'error': error})

        if User.objects.filter(username=username).exists():
            error = 'Username already taken.'
            return render(request, 'registration.html', {'error': error})

        if User.objects.filter(email=email).exists():
            error = 'Email already registered.'
            return render(request, 'registration.html', {'error': error})

        # Create the user (password will be hashed)
        user = User.objects.create_user(username=username, email=email, password=password)
        user.first_name = fullname
        user.save()

        # Create profile with extra fields
        try:
            age_val = int(age) if age else None
        except (ValueError, TypeError):
            age_val = None
        Profile.objects.create(user=user, full_name=fullname, age=age_val)

        # Log the user in and redirect
        auth_login(request, user)
        return redirect('dashboard')

    return render(request, 'registration.html')


def generate_chatbot_response(message, jobs):
    text = message.lower()
    response = 'I’m here to help you find suitable jobs. Tell me your preferred role, industry, or skill set.'
    # Short contextual responses
    if 'data' in text or 'science' in text or 'ml' in text or 'machine learning' in text:
        response = 'You seem interested in AI/data roles. Here are some matches I found.'
    elif 'remote' in text:
        response = 'Looking for remote roles — here are remote-friendly openings.'
    elif 'intern' in text or 'internship' in text:
        response = 'Internship opportunities are available. These could be a good fit.'
    elif 'senior' in text or 'engineer' in text:
        response = 'Engineering-level roles available; see suggestions below.'
    elif 'help' in text or 'find' in text or 'suitable' in text:
        response = 'Tell me your skills or the type of job you want, and I’ll suggest openings that match your profile.'
    elif 'resume' in text or 'profile' in text:
        response = 'You can also use the Resume Maker & Analyzer to make your resume ATS-friendly before applying.'

    # Build structured suggestions
    suggestions = []
    for job in jobs:
        match = False
        tags_lower = [t.lower() for t in job.get('tags', [])]
        title_lower = job.get('title', '').lower()
        location_lower = job.get('location', '').lower()

        if any(k in text for k in ['ai', 'machine learning', 'ml', 'data']) and any('machine' in t or 'ai' in t or 'data' in t for t in tags_lower):
            match = True
        if 'remote' in text and 'remote' in location_lower:
            match = True
        if 'intern' in text and 'internship' in tags_lower:
            match = True
        if ('senior' in text or 'engineer' in text) and ('engineer' in title_lower or any('engineer' in t for t in tags_lower)):
            match = True

        if match:
            suggestions.append({
                'title': job.get('title'),
                'slug': job.get('slug'),
                'company': job.get('company'),
                'location': job.get('location'),
                'link': job.get('external_link') or f"/login/apply/{job.get('slug')}/",
                'external': bool(job.get('external_link')),
            })

    # Fallback: if user asked very generally, suggest top jobs
    if not suggestions and any(k in text for k in ['ai', 'data', 'intern', 'remote', 'engineer']):
        for job in jobs[:3]:
            suggestions.append({
                'title': job['title'],
                'slug': job['slug'],
                'company': job['company'],
                'location': job['location'],
                'link': job.get('external_link') or f"/login/apply/{job.get('slug')}/",
                'external': bool(job.get('external_link')),
            })

    return response, suggestions


from .utils.job_fetcher import fetch_live_jobs


def dashboard_view(request):
    # Sample static jobs (fallback)
    jobs = [
        {
            'slug': 'amazon-machine-learning-intern',
            'title': 'Machine Learning Intern',
            'company': 'Amazon',
            'location': 'Seattle, WA / Remote',
            'summary': 'Internship with Amazon ML team focused on recommendation and personalization systems.',
            'tags': ['Machine Learning', 'Python', 'Internship'],
            'posted': '1 day ago'
        },
        {
            'slug': 'google-ai-research-intern',
            'title': 'AI Research Intern',
            'company': 'Google',
            'location': 'Mountain View, CA / Remote',
            'summary': 'Internship on Google Research with deep learning prototyping and model evaluation.',
            'tags': ['AI Research', 'TensorFlow', 'Internship'],
            'posted': '3 days ago'
        },
        {
            'slug': 'microsoft-ai-engineer',
            'title': 'AI Engineer',
            'company': 'Microsoft',
            'location': 'Redmond, WA',
            'summary': 'Full-time role building AI solutions on Azure Machine Learning and cognitive services.',
            'tags': ['Azure', 'AI', 'Full-time'],
            'posted': '5 days ago'
        },
        {
            'slug': 'nvidia-deep-learning-engineer',
            'title': 'Deep Learning Engineer',
            'company': 'NVIDIA',
            'location': 'Santa Clara, CA / Remote',
            'summary': 'Full-time role on GPU-accelerated deep learning for computer vision and robotics.',
            'tags': ['Deep Learning', 'GPU', 'Full-time'],
            'posted': '1 week ago'
        },
        {
            'slug': 'ibm-data-science-intern',
            'title': 'Data Science Intern',
            'company': 'IBM',
            'location': 'Remote',
            'summary': 'Remote internship supporting analytics, dashboards, and model validation for client projects.',
            'tags': ['Data Science', 'Remote', 'Internship'],
            'posted': '2 days ago'
        },
        {
            'slug': 'adobe-applied-science-intern',
            'title': 'Applied Science Intern',
            'company': 'Adobe',
            'location': 'San Jose, CA / Remote',
            'summary': 'Internship prototyping AI and computer vision features for Adobe’s creative products.',
            'tags': ['Applied Science', 'Computer Vision', 'Internship'],
            'posted': '4 days ago'
        }
    ]

    recommendations = [
        {'text': 'Improve your resume', 'link': '/login/resume/'},
        {'text': 'Top AI interview tips', 'link': '#'},
        {'text': 'Courses: Deep Learning Specialization', 'link': '#'},
    ]

    # Live job sources (best-effort). Add or replace URLs with official company career pages.
    JOB_SOURCES = [
        {'name': 'Amazon', 'url': 'https://www.amazon.jobs/en/'},
        {'name': 'Google', 'url': 'https://careers.google.com/jobs/results/'},
        {'name': 'Microsoft', 'url': 'https://careers.microsoft.com/us/en/search-results'},
        {'name': 'NVIDIA', 'url': 'https://www.nvidia.com/en-us/about-nvidia/careers/'},
        {'name': 'IBM', 'url': 'https://careers.ibm.com/'},
        {'name': 'Adobe', 'url': 'https://careers.adobe.com/'},
    ]

    # Attempt to fetch live jobs; fall back to static `jobs` on failure
    try:
        live_jobs = fetch_live_jobs(JOB_SOURCES, limit_per_source=6)
        # Merge live jobs into the top of the feed
        combined_jobs = []
        for lj in live_jobs:
            apply_url = lj.get('link')
            combined_jobs.append({
                'slug': lj.get('title', '').lower().replace(' ', '-'),
                'title': lj.get('title'),
                'company': lj.get('company'),
                'location': lj.get('location'),
                'summary': lj.get('title'),
                'tags': ['Live', 'External'],
                'posted': 'Live',
                'external_link': lj.get('link'),
                'apply_url': apply_url,
                'external': bool(apply_url)
            })
        combined_jobs.extend(jobs)
    except Exception:
        combined_jobs = jobs

    # Handle chat submissions and persist session history
    chat_history = request.session.get('chat_history', [])
    if request.method == 'POST':
        if request.POST.get('action') == 'clear_chat':
            chat_history = []
            request.session['chat_history'] = chat_history
        elif request.POST.get('chat_message') is not None:
            user_message = request.POST.get('chat_message', '').strip()
            if user_message:
                # record user message
                chat_history.append({'sender': 'user', 'message': user_message})
                # generate bot response and structured suggestions
                bot_reply, suggestions = generate_chatbot_response(user_message, combined_jobs)
                chat_history.append({'sender': 'bot', 'message': bot_reply, 'suggestions': suggestions})
                request.session['chat_history'] = chat_history

    context = {'jobs': combined_jobs, 'recommendations': recommendations, 'chat_history': chat_history}
    return render(request, 'dashboard.html', context)