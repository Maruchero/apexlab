from django.core.management.base import BaseCommand, CommandError
from f1_analytics.openf1_client import verify_api, fetch_years, fetch_meetings, fetch_sessions, fetch_drivers, fetch_telemetry

class Command(BaseCommand):
    help = 'Test OpenF1 API integration'
    
    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Testing OpenF1 API Integration\n'))
        self.stdout.write('Step 1: Verifying API...')
        if not verify_api():
            raise CommandError('API not accessible')
        self.stdout.write(self.style.SUCCESS('✓ API is accessible\n'))
        
        self.stdout.write('Step 2: Fetching years...')
        years = fetch_years()
        if not years:
            raise CommandError('Failed to fetch years')
        self.stdout.write(self.style.SUCCESS(f'✓ Found {len(years)} years: {years[-5:]}\n'))
        
        year = years[-1]
        self.stdout.write(f'Step 3: Fetching meetings for {year}...')
        meetings = fetch_meetings(year)
        if not meetings:
            raise CommandError(f'No meetings for {year}')
        self.stdout.write(self.style.SUCCESS(f'✓ Found {len(meetings)} meetings'))
        for m in meetings[:3]:
            self.stdout.write(f'    - {m.get("meeting_name")}')
        self.stdout.write()
        
        self.stdout.write(self.style.SUCCESS('✓ API integration test complete!'))
