from django.core.management.base import BaseCommand
from municipalities.models import County


class Command(BaseCommand):
    help = 'Load New Jersey counties data'

    def handle(self, *args, **options):
        # NJ Counties data
        counties_data = [
            {'name': 'Atlantic', 'code': 'ATL', 'population': 274549, 'area_sq_miles': 555.4},
            {'name': 'Bergen', 'code': 'BER', 'population': 955732, 'area_sq_miles': 233.3},
            {'name': 'Burlington', 'code': 'BUR', 'population': 461860, 'area_sq_miles': 805.1},
            {'name': 'Camden', 'code': 'CAM', 'population': 523485, 'area_sq_miles': 221.3},
            {'name': 'Cape May', 'code': 'CAP', 'population': 95004, 'area_sq_miles': 251.0},
            {'name': 'Cumberland', 'code': 'CUM', 'population': 149527, 'area_sq_miles': 489.0},
            {'name': 'Essex', 'code': 'ESS', 'population': 863728, 'area_sq_miles': 126.2},
            {'name': 'Gloucester', 'code': 'GLO', 'population': 302294, 'area_sq_miles': 325.0},
            {'name': 'Hudson', 'code': 'HUD', 'population': 724854, 'area_sq_miles': 46.2},
            {'name': 'Hunterdon', 'code': 'HUN', 'population': 128947, 'area_sq_miles': 430.0},
            {'name': 'Mercer', 'code': 'MER', 'population': 387340, 'area_sq_miles': 225.2},
            {'name': 'Middlesex', 'code': 'MID', 'population': 863162, 'area_sq_miles': 311.3},
            {'name': 'Monmouth', 'code': 'MON', 'population': 615301, 'area_sq_miles': 472.1},
            {'name': 'Morris', 'code': 'MOR', 'population': 509285, 'area_sq_miles': 469.0},
            {'name': 'Ocean', 'code': 'OCE', 'population': 637229, 'area_sq_miles': 916.0},
            {'name': 'Passaic', 'code': 'PAS', 'population': 524118, 'area_sq_miles': 185.0},
            {'name': 'Salem', 'code': 'SAL', 'population': 65438, 'area_sq_miles': 338.0},
            {'name': 'Somerset', 'code': 'SOM', 'population': 345361, 'area_sq_miles': 304.9},
            {'name': 'Sussex', 'code': 'SUS', 'population': 144221, 'area_sq_miles': 521.0},
            {'name': 'Union', 'code': 'UNI', 'population': 575345, 'area_sq_miles': 105.4},
            {'name': 'Warren', 'code': 'WAR', 'population': 109632, 'area_sq_miles': 357.0},
        ]

        created_count = 0
        updated_count = 0

        for county_data in counties_data:
            county, created = County.objects.get_or_create(
                code=county_data['code'],
                defaults=county_data
            )
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Created county: {county.name}')
                )
            else:
                # Update existing county
                for key, value in county_data.items():
                    if key != 'code':
                        setattr(county, key, value)
                county.save()
                updated_count += 1
                self.stdout.write(
                    self.style.WARNING(f'Updated county: {county.name}')
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully processed {len(counties_data)} counties. '
                f'Created: {created_count}, Updated: {updated_count}'
            )
        )
