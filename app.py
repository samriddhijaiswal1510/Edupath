"""
EDU-PATH - Personalized Learning Path and Career Recommendation System
Flask Backend Application
"""

from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import os
from datetime import datetime

# Initialize Flask app
app = Flask(__name__)
app.secret_key = 'edu-path-secret-key-2024'  # Required for session management

# Career recommendation logic based on quiz answers
CAREER_RECOMMENDATIONS = {
    'technology': {
        'beginner': {
            'career_change': ('Junior Software Developer', 'Start your journey in tech with foundational programming skills. Learn Python, JavaScript, and basic web development to build a solid foundation for your new career.'),
            'skill_up': ('Frontend Developer', 'Enhance your web development skills by mastering modern frameworks like React or Vue. Focus on responsive design and user experience principles.'),
            'new_job': ('Full Stack Developer', 'Prepare for a full-stack role by learning both frontend and backend technologies. Build complete applications to showcase your versatility.'),
            'entrepreneurship': ('Tech Founder', 'Develop the technical skills needed to build your own product. Learn MVP development, cloud services, and agile methodologies.')
        },
        'intermediate': {
            'career_change': ('Data Scientist', 'Leverage your analytical skills to transition into data science. Learn machine learning, statistical analysis, and data visualization techniques.'),
            'skill_up': ('DevOps Engineer', 'Advance your career by mastering DevOps practices. Learn CI/CD pipelines, cloud infrastructure, and containerization with Docker and Kubernetes.'),
            'new_job': ('Software Architect', 'Prepare for senior roles by learning system design, architectural patterns, and scalability principles.'),
            'entrepreneurship': ('CTO / Technical Lead', 'Develop leadership and technical skills to lead engineering teams and make strategic technology decisions.')
        },
        'advanced': {
            'career_change': ('AI Research Scientist', 'Transition into cutting-edge AI research. Focus on deep learning, neural networks, and advanced algorithm development.'),
            'skill_up': ('Principal Engineer', 'Reach the pinnacle of technical excellence by mastering complex system design, mentoring teams, and driving technical innovation.'),
            'new_job': ('Engineering Manager', 'Move into leadership while maintaining technical depth. Learn team management, project planning, and strategic thinking.'),
            'entrepreneurship': ('Tech Entrepreneur / Advisor', 'Build multiple products or advise startups. Combine deep technical expertise with business acumen and market understanding.')
        }
    },
    'design': {
        'beginner': {
            'career_change': ('UI Designer', 'Start your design journey by learning visual design principles, color theory, and typography. Master design tools like Figma and Adobe XD.'),
            'skill_up': ('Visual Designer', 'Enhance your visual communication skills. Learn advanced techniques in branding, illustration, and motion graphics.'),
            'new_job': ('Junior UX Designer', 'Prepare for UX roles by learning user research, wireframing, and prototyping. Build a portfolio showcasing user-centered design.'),
            'entrepreneurship': ('Creative Director', 'Develop the vision and leadership skills to guide creative teams and define brand aesthetics for your own agency.')
        },
        'intermediate': {
            'career_change': ('UX Designer', 'Transition into UX with user research skills, interaction design principles, and usability testing methodologies.'),
            'skill_up': ('Product Designer', 'Expand your skills to cover the entire product design lifecycle, from research and ideation to prototyping and testing.'),
            'new_job': ('Senior UI/UX Designer', 'Lead design projects with confidence. Mentor juniors and establish design systems for consistent user experiences.'),
            'entrepreneurship': ('Design Studio Founder', 'Launch your own design consultancy. Learn client management, project scoping, and business development.')
        },
        'advanced': {
            'career_change': ('Design Researcher', 'Focus on strategic design research, ethnographic studies, and translating insights into actionable design strategies.'),
            'skill_up': ('Design Systems Architect', 'Specialize in creating and maintaining large-scale design systems that ensure consistency across enterprise products.'),
            'new_job': ('Head of Design', 'Lead design organizations, establish design culture, and drive design strategy at the executive level.'),
            'entrepreneurship': ('Design Tech Founder', 'Build design tools or platforms. Combine design expertise with product management and entrepreneurship.')
        }
    },
    'business': {
        'beginner': {
            'career_change': ('Business Analyst', 'Start by learning data analysis, requirement gathering, and process documentation. Bridge the gap between business and technology.'),
            'skill_up': ('Project Coordinator', 'Develop project management fundamentals, stakeholder communication, and basic Agile methodologies.'),
            'new_job': ('Marketing Specialist', 'Learn digital marketing, market research, and campaign management to drive business growth.'),
            'entrepreneurship': ('Startup Founder', 'Begin your entrepreneurial journey by learning business model canvas, customer discovery, and MVP development.')
        },
        'intermediate': {
            'career_change': ('Product Manager', 'Transition into product management by learning roadmap planning, feature prioritization, and cross-functional leadership.'),
            'skill_up': ('Strategy Consultant', 'Enhance your strategic thinking, market analysis, and organizational transformation capabilities.'),
            'new_job': ('Operations Manager', 'Oversee business operations, optimize processes, and lead teams to achieve operational excellence.'),
            'entrepreneurship': ('Scale-up Founder', 'Grow your existing business through strategic planning, fundraising, and team expansion.')
        },
        'advanced': {
            'career_change': ('Chief Strategy Officer', 'Lead organizational strategy, M&A planning, and long-term business transformation initiatives.'),
            'skill_up': ('Executive Coach', 'Develop leadership coaching skills to guide C-suite executives and high-potential leaders.'),
            'new_job': ('VP of Operations', 'Drive operational excellence across global teams, implement digital transformation, and optimize supply chains.'),
            'entrepreneurship': ('Serial Entrepreneur / Investor', 'Build and exit multiple ventures. Transition into venture capital or private equity with deep operational expertise.')
        }
    },
    'science': {
        'beginner': {
            'career_change': ('Research Assistant', 'Start in academic or corporate research by learning laboratory techniques, data collection, and research methodology.'),
            'skill_up': ('Laboratory Technician', 'Advance your technical skills in specialized equipment, safety protocols, and quality control processes.'),
            'new_job': ('Quality Assurance Analyst', 'Apply scientific methodology to product testing, quality control, and process improvement in industry.'),
            'entrepreneurship': ('Science Communicator', 'Bridge science and public understanding through writing, content creation, and educational programs.')
        },
        'intermediate': {
            'career_change': ('Research Scientist', 'Lead independent research projects, publish papers, and contribute to scientific advancement in your field.'),
            'skill_up': ('Senior Researcher', 'Mentor junior researchers, secure funding through grants, and establish research collaborations.'),
            'new_job': ('R&D Manager', 'Oversee research and development initiatives, manage budgets, and translate research into commercial products.'),
            'entrepreneurship': ('Biotech / Tech Startup Founder', 'Commercialize research discoveries. Learn patenting, regulatory affairs, and scientific business development.')
        },
        'advanced': {
            'career_change': ('Principal Investigator', 'Lead major research programs, direct laboratories, and shape the direction of scientific inquiry.'),
            'skill_up': ('Distinguished Scientist', 'Achieve recognition through groundbreaking research, prestigious publications, and international collaborations.'),
            'new_job': ('Chief Scientific Officer', 'Provide scientific leadership at the executive level, guide R&D strategy, and represent the company scientifically.'),
            'entrepreneurship': ('Research Institution Founder', 'Establish research institutes, think tanks, or scientific consulting firms with global impact.')
        }
    },
    'healthcare': {
        'beginner': {
            'career_change': ('Healthcare Assistant', 'Start in patient care with foundational medical knowledge, empathy skills, and clinical support abilities.'),
            'skill_up': ('Medical Technician', 'Develop specialized skills in medical equipment operation, patient monitoring, and clinical procedures.'),
            'new_job': ('Health Information Specialist', 'Manage patient data, ensure privacy compliance, and support healthcare operations with information systems.'),
            'entrepreneurship': ('Wellness Coach', 'Build a practice helping individuals achieve health goals through nutrition, fitness, and lifestyle coaching.')
        },
        'intermediate': {
            'career_change': ('Nurse / Healthcare Professional', 'Transition into direct patient care with specialized training, certifications, and clinical expertise.'),
            'skill_up': ('Healthcare Administrator', 'Manage clinics, hospitals, or healthcare departments. Learn healthcare policy, finance, and operations.'),
            'new_job': ('Clinical Research Coordinator', 'Manage clinical trials, ensure regulatory compliance, and coordinate between research teams and participants.'),
            'entrepreneurship': ('Healthcare Consultant', 'Advise healthcare organizations on process improvement, technology adoption, and patient experience.')
        },
        'advanced': {
            'career_change': ('Physician / Specialist', 'Achieve medical expertise through extensive training, residencies, and board certifications in your chosen specialty.'),
            'skill_up': ('Hospital Director', 'Lead healthcare facilities, manage large teams, and ensure quality patient care at the organizational level.'),
            'new_job': ('Chief Medical Officer', 'Provide medical leadership, ensure clinical excellence, and guide healthcare strategy for large organizations.'),
            'entrepreneurship': ('Healthcare Innovation Founder', 'Build telemedicine platforms, health tech startups, or innovative care delivery models.')
        }
    },
    'education': {
        'beginner': {
            'career_change': ('Teaching Assistant', 'Start supporting classroom instruction, learning educational methodologies, and understanding student needs.'),
            'skill_up': ('Curriculum Developer', 'Create educational content, lesson plans, and learning materials for various educational settings.'),
            'new_job': ('Online Instructor', 'Teach courses in virtual environments, utilizing educational technology and digital learning platforms.'),
            'entrepreneurship': ('Tutoring Business Owner', 'Build a tutoring practice, develop proprietary teaching methods, and help students achieve academic success.')
        },
        'intermediate': {
            'career_change': ('Teacher / Educator', 'Lead classrooms, develop pedagogical expertise, and inspire students in your subject area of expertise.'),
            'skill_up': ('Instructional Designer', 'Design comprehensive learning experiences, assessments, and educational programs using learning science principles.'),
            'new_job': ('Department Head', 'Lead educational departments, mentor teachers, and drive curriculum innovation and academic excellence.'),
            'entrepreneurship': ('EdTech Founder', 'Create educational technology solutions, learning apps, or online course platforms that scale education.')
        },
        'advanced': {
            'career_change': ('Professor / Academic Researcher', 'Contribute to academic knowledge through research, publication, and teaching at the university level.'),
            'skill_up': ('Dean / Academic Director', 'Lead academic divisions, shape educational policy, and drive institutional strategic planning.'),
            'new_job': ('Superintendent / Principal', 'Lead educational institutions, manage large teams, and ensure student success at scale.'),
            'entrepreneurship': ('Education Institution Founder', 'Start schools, universities, or alternative education programs with innovative approaches to learning.')
        }
    },
    'finance': {
        'beginner': {
            'career_change': ('Junior Financial Analyst', 'Learn financial modelling, Excel, and basic accounting principles to launch your finance career.'),
            'skill_up': ('Accounts Executive', 'Strengthen bookkeeping, tax filing, and financial reporting skills for career growth.'),
            'new_job': ('Banking Associate', 'Prepare for entry-level banking roles by mastering credit, retail banking, and customer finance.'),
            'entrepreneurship': ('Fintech Entrepreneur', 'Build a finance startup by learning payment systems, budgeting apps, and fintech regulations.'),
            'academic_research': ('Finance Research Assistant', 'Contribute to economic and financial research, learning econometrics and data analysis.'),
            'personal_dev': ('Personal Finance Expert', 'Master budgeting, investing, and wealth management for personal and professional growth.')
        },
        'intermediate': {
            'career_change': ('Investment Analyst', 'Transition into investment banking or asset management by mastering portfolio analysis and valuation.'),
            'skill_up': ('Financial Controller', 'Advance to senior finance roles by learning IFRS, auditing, and corporate governance.'),
            'new_job': ('Risk Manager', 'Secure a risk management role by mastering financial risk frameworks, derivatives, and compliance.'),
            'entrepreneurship': ('Finance Consultant', 'Launch a financial advisory practice serving SMEs and high-net-worth individuals.'),
            'academic_research': ('Quantitative Analyst', 'Apply mathematical models to financial data for research and algorithmic trading.'),
            'personal_dev': ('CFA Candidate', 'Pursue the CFA charter to deepen investment management and financial analysis skills.')
        },
        'advanced': {
            'career_change': ('Chief Financial Officer', 'Step into CFO roles by mastering corporate finance strategy, M&A, and board-level reporting.'),
            'skill_up': ('Portfolio Manager', 'Manage large investment portfolios, lead analyst teams, and drive fund performance.'),
            'new_job': ('Private Equity Director', 'Lead PE deals, due diligence, and portfolio company management at senior level.'),
            'entrepreneurship': ('Venture Capital Partner', 'Invest in startups, structure deals, and drive returns in the VC ecosystem.'),
            'academic_research': ('Finance Professor / Researcher', 'Publish in top finance journals and lead academic research in capital markets or corporate finance.'),
            'personal_dev': ('Wealth Strategist', 'Develop holistic wealth management expertise across tax, estate, and investment planning.')
        }
    },
    'law': {
        'beginner': {
            'career_change': ('Paralegal', 'Support legal professionals through research, documentation, and case preparation.'),
            'skill_up': ('Legal Research Specialist', 'Advance your legal knowledge through case law analysis, statutory interpretation, and writing.'),
            'new_job': ('Court Clerk / Legal Assistant', 'Enter the legal field in administrative and judicial support roles.'),
            'entrepreneurship': ('Legal Tech Founder', 'Build tools that automate legal workflows, contract analysis, or legal aid access.'),
            'academic_research': ('Law Research Assistant', 'Assist professors and practitioners in legal research, comparative law, and policy analysis.'),
            'personal_dev': ('Legal Literacy Advocate', 'Educate communities on their legal rights and access to justice.')
        },
        'intermediate': {
            'career_change': ('Corporate Lawyer', 'Transition into corporate law by mastering contracts, M&A, and company compliance.'),
            'skill_up': ('Litigation Associate', 'Sharpen courtroom skills, advocacy, and legal strategy for a litigation career.'),
            'new_job': ('In-House Counsel', 'Join a company\'s legal team and handle contracts, compliance, and IP matters.'),
            'entrepreneurship': ('Legal Consultant', 'Provide legal advisory services to businesses on a freelance or boutique firm basis.'),
            'academic_research': ('Legal Scholar', 'Contribute articles to law journals and engage in policy-oriented research.'),
            'personal_dev': ('Bar Exam Candidate', 'Prepare rigorously for bar exams and professional legal certifications.')
        },
        'advanced': {
            'career_change': ('Senior Partner', 'Lead a law firm practice area, mentor junior lawyers, and drive client relationships.'),
            'skill_up': ('Judicial Officer / Arbitrator', 'Move into judicial or dispute resolution roles using your deep legal expertise.'),
            'new_job': ('General Counsel', 'Serve as the chief legal officer of a major corporation or institution.'),
            'entrepreneurship': ('Law Firm Founder', 'Establish and grow your own law firm with a focus on niche or underserved practice areas.'),
            'academic_research': ('Law Professor', 'Shape the next generation of lawyers and contribute landmark research to legal academia.'),
            'personal_dev': ('Legal Thought Leader', 'Influence legal reform through writing, speaking, and public advocacy.')
        }
    },
    'arts': {
        'beginner': {
            'career_change': ('Freelance Artist / Illustrator', 'Build a client base by developing a strong portfolio in illustration, painting, or digital art.'),
            'skill_up': ('Art Studio Assistant', 'Learn technique and craft by assisting established artists and working in creative studios.'),
            'new_job': ('Gallery Assistant', 'Enter the art world through gallery operations, curation support, and artist liaison roles.'),
            'entrepreneurship': ('Etsy / Creative Shop Owner', 'Sell original art and prints online, building a brand around your creative style.'),
            'academic_research': ('Art History Researcher', 'Study and document artistic movements, archival materials, and cultural history.'),
            'personal_dev': ('Creative Skills Builder', 'Develop drawing, painting, or digital art skills through structured practice and courses.')
        },
        'intermediate': {
            'career_change': ('Graphic Designer', 'Apply artistic skills commercially through branding, advertising, and visual communication.'),
            'skill_up': ('Multimedia Artist', 'Expand into video, animation, and interactive media to grow your creative portfolio.'),
            'new_job': ('Art Director', 'Lead creative vision for projects in advertising, publishing, or entertainment.'),
            'entrepreneurship': ('Creative Agency Founder', 'Launch a boutique creative agency offering design, branding, and content services.'),
            'academic_research': ('Arts Academic', 'Pursue graduate study in fine arts, contribute to art theory and cultural research.'),
            'personal_dev': ('Master Craftsperson', 'Deepen mastery in a specific art form through dedicated practice and mentorship.')
        },
        'advanced': {
            'career_change': ('Renowned Artist', 'Build an internationally recognized artistic practice through exhibitions and residencies.'),
            'skill_up': ('Creative Director', 'Lead creative departments for top brands, studios, or cultural institutions.'),
            'new_job': ('Museum Curator / Director', 'Oversee collections, exhibitions, and cultural programs at leading art institutions.'),
            'entrepreneurship': ('Arts Entrepreneur', 'Found arts organizations, creative incubators, or cultural event enterprises.'),
            'academic_research': ('Arts Professor & Researcher', 'Lead MFA programs, publish in arts journals, and shape contemporary art discourse.'),
            'personal_dev': ('Artistic Legacy Builder', 'Create a lasting body of work that influences future generations of artists.')
        }
    },
    'engineering': {
        'beginner': {
            'career_change': ('Junior Engineer', 'Enter engineering by mastering CAD tools, basic mechanics, and engineering mathematics.'),
            'skill_up': ('Engineering Technician', 'Develop hands-on lab, testing, and fabrication skills across civil, mechanical, or electrical disciplines.'),
            'new_job': ('Graduate Engineer', 'Secure an entry-level engineering role by building a portfolio of academic and personal projects.'),
            'entrepreneurship': ('Hardware Startup Founder', 'Build a physical product startup using prototyping, PCB design, and maker skills.'),
            'academic_research': ('Engineering Research Assistant', 'Support faculty research in structural, materials, or systems engineering.'),
            'personal_dev': ('Maker & Tinkerer', 'Develop practical engineering skills through DIY projects, robotics, and electronics.')
        },
        'intermediate': {
            'career_change': ('Mechanical / Civil / Electrical Engineer', 'Transition to a specialised engineering discipline with professional certifications and project experience.'),
            'skill_up': ('Project Engineer', 'Lead engineering projects, manage timelines and budgets, and coordinate multi-discipline teams.'),
            'new_job': ('Senior Engineer', 'Prepare for senior roles by mastering complex system design, codes, and technical leadership.'),
            'entrepreneurship': ('Engineering Consultant', 'Offer specialised engineering advisory services to industry and infrastructure clients.'),
            'academic_research': ('Research Engineer', 'Contribute to applied research in advanced materials, renewable energy, or smart systems.'),
            'personal_dev': ('Professional Engineer (PE)', 'Pursue professional engineering licensure for career advancement and credibility.')
        },
        'advanced': {
            'career_change': ('Chief Engineer / CTO', 'Lead engineering organisations, drive innovation strategy, and manage large technical teams.'),
            'skill_up': ('Principal Engineer / Fellow', 'Attain the highest levels of technical expertise and contribute to industry standards.'),
            'new_job': ('VP of Engineering', 'Oversee engineering divisions, align technical work with business goals, and scale teams.'),
            'entrepreneurship': ('Deep Tech Founder', 'Build a company around breakthrough engineering innovation in robotics, energy, or biotech.'),
            'academic_research': ('Engineering Professor & Inventor', 'Lead research labs, file patents, and advance the frontier of engineering science.'),
            'personal_dev': ('Engineering Thought Leader', 'Shape industry through speaking, writing, and mentoring the next generation of engineers.')
        }
    }
}

# Roadmap templates for each career level
ROADMAP_TEMPLATES = {
    'beginner': [
        {'title': 'Foundation Module', 'description': 'Learn core concepts, terminology, and basic principles. Complete introductory courses and readings.'},
        {'title': 'Practical Application', 'description': 'Apply knowledge through simple projects and exercises. Build confidence with hands-on practice.'},
        {'title': 'Tool Proficiency', 'description': 'Master essential tools and technologies used in the field. Complete tutorials and guided exercises.'},
        {'title': 'Portfolio Project', 'description': 'Create your first complete project to demonstrate learning. Document your process and outcomes.'},
        {'title': 'Professional Preparation', 'description': 'Prepare resume, LinkedIn profile, and interview skills. Network with professionals in your target field.'}
    ],
    'intermediate': [
        {'title': 'Advanced Concepts', 'description': 'Deep dive into complex topics and specialized knowledge areas. Study advanced frameworks and methodologies.'},
        {'title': 'Real-World Projects', 'description': 'Complete projects that mirror professional work. Collaborate with others and use industry best practices.'},
        {'title': 'Specialization Track', 'description': 'Choose and develop expertise in a specific sub-field. Complete specialized certifications or courses.'},
        {'title': 'Leadership Skills', 'description': 'Develop mentoring, communication, and project management abilities. Lead small teams or initiatives.'},
        {'title': 'Career Advancement', 'description': 'Target senior roles through strategic networking, thought leadership, and demonstrating expertise.'}
    ],
    'advanced': [
        {'title': 'Mastery Level Study', 'description': 'Pursue doctoral-level research or equivalent deep study. Contribute original knowledge to the field.'},
        {'title': 'Strategic Projects', 'description': 'Lead complex, high-impact initiatives that drive organizational or industry-level change.'},
        {'title': 'Thought Leadership', 'description': 'Publish papers, speak at conferences, and establish yourself as an authority in your domain.'},
        {'title': 'Organizational Impact', 'description': 'Mentor others, establish best practices, and drive innovation at the organizational level.'},
        {'title': 'Legacy Building', 'description': 'Create lasting impact through frameworks, methodologies, or institutions that outlast your direct involvement.'}
    ]
}


@app.route('/')
def index():
    """Home/Dashboard page"""
    # Get progress from session or default to 0
    progress = session.get('progress', 0)
    has_career = 'career' in session
    logged_in = session.get('logged_in', False)
    user_email = session.get('user_email', '')
    return render_template('index.html', progress=progress, has_career=has_career,
                           logged_in=logged_in, user_email=user_email)


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if request.method == 'POST':
        # Simple login simulation (in production, use proper authentication)
        email = request.form.get('email')
        password = request.form.get('password')

        # Store login state in session
        session['logged_in'] = True
        session['user_email'] = email
        session['login_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # Redirect to dashboard after login
        return redirect(url_for('index'))

    return render_template('login.html')


@app.route('/logout')
def logout():
    """Logout and clear session"""
    session.clear()
    return redirect(url_for('index'))


@app.route('/quiz', methods=['GET', 'POST'])
def quiz():
    """Career Quiz page"""
    logged_in = session.get('logged_in', False)
    user_email = session.get('user_email', '')
    if request.method == 'POST':
        # Get quiz answers
        interest = request.form.get('interest')
        skill_level = request.form.get('skill_level')
        goal = request.form.get('goal')

        # Validate inputs
        if not all([interest, skill_level, goal]):
            return render_template('quiz.html', error='Please answer all questions.',
                                   logged_in=logged_in, user_email=user_email)

        # Store in session
        session['interest'] = interest
        session['skill_level'] = skill_level
        session['goal'] = goal

        # Calculate recommendation
        try:
            career, description = CAREER_RECOMMENDATIONS[interest][skill_level][goal]
        except KeyError:
            # Fallback if combination doesn't exist
            career = 'Professional Consultant'
            description = 'A versatile career path that leverages your unique combination of interests and skills.'

        # Store recommendation in session
        session['career'] = career
        session['description'] = description
        session['roadmap'] = ROADMAP_TEMPLATES[skill_level]

        # Redirect to results page
        return redirect(url_for('result'))

    return render_template('quiz.html', logged_in=logged_in, user_email=user_email)


@app.route('/result')
def result():
    """Career Recommendation Result page"""
    # Get recommendation from session
    career = session.get('career')
    description = session.get('description')
    roadmap = session.get('roadmap', [])

    # If no recommendation exists, redirect to quiz
    if not career:
        return redirect(url_for('quiz'))

    return render_template('result.html',
                         career=career,
                         description=description,
                         roadmap=roadmap)


@app.route('/progress')
def progress():
    """Progress Tracker page"""
    # Get career info if available
    career = session.get('career', None)
    logged_in = session.get('logged_in', False)
    user_email = session.get('user_email', '')

    # Sample checklist items (in production, fetch from database)
    checklist_items = [
        {'id': 1, 'text': 'Complete Foundation Module', 'category': 'Required'},
        {'id': 2, 'text': 'Build First Practice Project', 'category': 'Project'},
        {'id': 3, 'text': 'Complete Technical Deep-Dive', 'category': 'Required'},
        {'id': 4, 'text': 'Create Portfolio Project', 'category': 'Milestone'},
        {'id': 5, 'text': 'Final Certification', 'category': 'Final'},
    ]

    return render_template('progress.html',
                         career=career,
                         checklist_items=checklist_items,
                         logged_in=logged_in,
                         user_email=user_email)


@app.route('/api/save-progress', methods=['POST'])
def save_progress():
    """API endpoint to save progress from JavaScript"""
    data = request.get_json()
    if data and 'progress' in data:
        session['progress'] = data['progress']
        return jsonify({'status': 'success'})
    return jsonify({'status': 'error', 'message': 'Invalid data'}), 400


@app.route('/api/get-progress', methods=['GET'])
def get_progress():
    """API endpoint to get current progress"""
    return jsonify({
        'progress': session.get('progress', 0),
        'career': session.get('career', None)
    })


@app.route('/resources')
def resources():
    """Resources page"""
    logged_in = session.get('logged_in', False)
    user_email = session.get('user_email', '')
    return render_template('resources.html', logged_in=logged_in, user_email=user_email)


@app.errorhandler(404)
def page_not_found(e):
    """Handle 404 errors"""
    return render_template('index.html'), 404


@app.context_processor
def utility_processor():
    """Make utility functions available in templates"""
    def get_nav_class(current_endpoint, target_endpoint):
        """Return active class if current page matches"""
        if current_endpoint == target_endpoint:
            return 'text-blue-700 dark:text-blue-400 font-bold border-r-4 border-blue-700 dark:border-blue-400 bg-blue-50 dark:bg-blue-900/20'
        return 'text-slate-500 dark:text-slate-400 font-medium hover:bg-blue-100/50 dark:hover:bg-blue-800/30'

    def get_top_nav_class(current_endpoint, target_endpoint):
        """Return active class for top nav"""
        if current_endpoint == target_endpoint:
            return 'text-blue-700 dark:text-blue-400 border-b-2 border-blue-700 dark:border-blue-400 pb-1 font-inter text-sm font-medium tracking-wide'
        return 'text-slate-600 dark:text-slate-400 font-inter text-sm font-medium tracking-wide hover:text-blue-600 transition-all'

    return dict(
        get_nav_class=get_nav_class,
        get_top_nav_class=get_top_nav_class
    )


if __name__ == '__main__':
    # Create required directories if they don't exist
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)

    # Run the Flask app
    app.run(debug=True, host='0.0.0.0', port=5000)
