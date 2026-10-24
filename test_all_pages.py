import os
import sys
import traceback
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gov_schemes.settings')
django.setup()

from django.test import Client
from django.contrib.auth.models import User
from schemesapp.models import Scheme, Application, Feedback, Notification, UserDetails

def run_tests():
    schemes = list(Scheme.objects.all())
    applications = list(Application.objects.all())
    feedbacks = list(Feedback.objects.all())

    first_scheme = schemes[0] if schemes else None
    first_app = applications[0] if applications else None
    first_fb = feedbacks[0] if feedbacks else None

    # Users
    anon_client = Client()
    
    citizen_user = User.objects.filter(is_superuser=False).exclude(groups__name='Employee').first()
    citizen_client = Client()
    if citizen_user:
        citizen_client.force_login(citizen_user)

    employee_user = User.objects.filter(groups__name='Employee').first()
    employee_client = Client()
    if employee_user:
        employee_client.force_login(employee_user)

    admin_user = User.objects.filter(is_superuser=True).first()
    admin_client = Client()
    if admin_user:
        admin_client.force_login(admin_user)

    # Routes to test
    routes = [
        ('/', 'Home (root)'),
        ('/home/', 'Home (alt)'),
        ('/schemes/', 'Scheme List'),
        ('/feedback/', 'Feedback Submission'),
        ('/feedbacks/', 'View Feedbacks'),
        ('/login/', 'Login Page'),
        ('/register/', 'Register Page'),
        ('/addemployee/', 'Add Employee'),
        ('/userdetails/', 'User Details Form'),
        ('/userdetails/view/', 'View User Details'),
        ('/userdetails/edit/', 'Edit User Details'),
        ('/check-eligibility/', 'Check All Eligibility'),
        ('/scrape/', 'Scrape Page'),
        ('/apply/', 'Apply Scheme Page'),
        ('/apply/success/', 'Apply Success Page'),
        ('/applications/', 'All Applications Page'),
        ('/favorites/', 'Favorites List'),
        ('/comparison/', 'Scheme Comparison'),
        ('/advanced-search/', 'Advanced Search'),
        ('/notifications/', 'Notifications Center'),
        ('/mission-vision/', 'Mission & Vision'),
        ('/leadership/', 'Leadership'),
        ('/partnerships/', 'Partnerships'),
        ('/transparency/', 'Transparency'),
        ('/central-schemes/', 'Central Schemes'),
        ('/downloads/', 'Downloads'),
        ('/faq/', 'FAQ'),
        ('/privacy-policy/', 'Privacy Policy'),
        ('/terms-of-service/', 'Terms of Service'),
        ('/under-development/', 'Under Development Page'),
        ('/robots.txt', 'Robots.txt'),
        ('/sitemap.xml', 'Sitemap.xml'),
        ('/opensearch.xml', 'OpenSearch.xml'),
        ('/schemeadd/', 'Add Scheme'),
    ]

    if first_scheme:
        routes.append((f'/scheme/{first_scheme.slug}/', f'Scheme Detail Slug ({first_scheme.slug})'))
        routes.append((f'/scheme/{first_scheme.id}/', f'Scheme Detail ID redirect ({first_scheme.id})'))
        routes.append((f'/eligibility/{first_scheme.id}/', f'Scheme Eligibility ({first_scheme.id})'))
        routes.append((f'/apply/?scheme_id={first_scheme.id}', f'Apply Scheme with ID ({first_scheme.id})'))
        routes.append((f'/comparison/?scheme1={first_scheme.id}', 'Comparison with scheme1'))
        if len(schemes) > 1:
            routes.append((f'/comparison/?scheme1={first_scheme.id}&scheme2={schemes[1].id}', 'Comparison with 2 schemes'))

    if first_app:
        routes.append((f'/application/{first_app.id}/timeline/', f'Application Timeline ({first_app.id})'))

    if first_fb:
        routes.append((f'/feedbacks/respond/{first_fb.id}/', f'Reply Feedback ({first_fb.id})'))

    # Add invalid / edge routes
    routes.append(('/non-existent-page-xyz-404/', '404 Edge Test'))
    routes.append(('/scheme/invalid-slug-99999/', 'Invalid Scheme Slug'))
    routes.append(('/application/999999/timeline/', 'Invalid App Timeline ID'))

    clients = [
        ('Anonymous', anon_client),
        (f'Citizen ({citizen_user.username if citizen_user else "none"})', citizen_client),
        (f'Employee ({employee_user.username if employee_user else "none"})', employee_client),
        (f'Admin ({admin_user.username if admin_user else "none"})', admin_client),
    ]

    print("=" * 80)
    print("STARTING COMPREHENSIVE ROUTE TESTING")
    print("=" * 80)

    results = []
    errors_500 = []

    for path, desc in routes:
        for client_name, client in clients:
            try:
                # We catch exceptions to see real tracebacks
                # Using raise_request_exception=False so client handles standard django responses
                # But to see 500 error tracebacks when DEBUG=True, Django test client actually raises exceptions!
                response = client.get(path)
                status = response.status_code
                results.append({
                    'path': path,
                    'desc': desc,
                    'client': client_name,
                    'status': status,
                    'error': None
                })
                if status == 500:
                    errors_500.append({
                        'path': path,
                        'desc': desc,
                        'client': client_name,
                        'status': 500,
                        'error': 'Returned HTTP 500 response',
                        'content': response.content.decode('utf-8', errors='ignore')[:500]
                    })
                print(f"[{status}] {client_name:<20} GET {path} ({desc})")
            except Exception as e:
                tb = traceback.format_exc()
                results.append({
                    'path': path,
                    'desc': desc,
                    'client': client_name,
                    'status': 500,
                    'error': str(e),
                    'traceback': tb
                })
                errors_500.append({
                    'path': path,
                    'desc': desc,
                    'client': client_name,
                    'status': 500,
                    'error': str(e),
                    'traceback': tb
                })
                print(f"[500 EXCEPTION] {client_name:<20} GET {path} ({desc}) -> {e}")

    import json

    with open('test_report.json', 'w', encoding='utf-8') as f:
        json.dump({'all_tests': results, 'errors_500': errors_500}, f, indent=2)

    print("\n" + "=" * 80)
    print(f"TEST SUMMARY: Total Tests: {len(results)} | 500 Errors: {len(errors_500)}")
    print("=" * 80)
    for err in errors_500:
        print(f"FAILED: [{err['client']}] {err['path']} -> {err['error']}")

if __name__ == '__main__':
    run_tests()
