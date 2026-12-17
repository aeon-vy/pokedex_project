import time

import requests
from django.core.management.base import BaseCommand
from django.db import transaction

from pokedex.models import Generation, Pokemon, Type

API = 'https://pokeapi.co/api/v2'


def id_from_url(url):
    """'https://pokeapi.co/api/v2/generation/3/' -> 3"""
    return int(url.rstrip('/').split('/')[-1])


class Command(BaseCommand):
    help = 'Import Pokémon (default forms only) from PokeAPI. Safe to re-run.'

    def add_arguments(self, parser):
        parser.add_argument('--start', type=int, default=1, help='First dex number (default 1)')
        parser.add_argument('--end', type=int, default=None, help='Last dex number (default: all species)')
        parser.add_argument('--delay', type=float, default=0.1, help='Seconds to wait between Pokémon')

    def handle(self, *args, **opts):
        self.session = requests.Session()
        end = opts['end'] or self.species_count()
        failures = []
        for number in range(opts['start'], end + 1):
            try:
                self.import_one(number)
            except requests.RequestException as exc:
                failures.append(number)
                self.stderr.write('#%s failed: %s' % (number, exc))
            time.sleep(opts['delay'])
        if failures:
            self.stdout.write(self.style.WARNING(
                'Finished with %d failure(s): %s. Re-run to retry (it is idempotent).'
                % (len(failures), failures)
            ))
        else:
            self.stdout.write(self.style.SUCCESS('Done.'))

    def get(self, path):
        resp = self.session.get(API + '/' + path, timeout=15)
        resp.raise_for_status()
        return resp.json()

    def species_count(self):
        return self.get('pokemon-species?limit=1')['count']

    def import_one(self, number):
        poke = self.get('pokemon/%s' % number)
        species = self.get('pokemon-species/%s' % number)

        gen_data = species['generation']
        sprites = poke['sprites']
        artwork = (
            sprites.get('other', {})
            .get('official-artwork', {})
            .get('front_default')
        )
        cries = poke.get('cries') or {}

        with transaction.atomic():
            generation, _ = Generation.objects.get_or_create(
                number=id_from_url(gen_data['url']),
                defaults={'name': gen_data['name']},
            )
            pokemon, _ = Pokemon.objects.update_or_create(
                number=poke['id'],
                defaults={
                    'name': poke['name'],
                    'generation': generation,
                    'sprite_url': artwork or sprites.get('front_default') or '',
                    'cry_url': cries.get('latest') or '',
                },
            )
            type_objs = []
            for entry in sorted(poke['types'], key=lambda t: t['slot']):
                type_obj, _ = Type.objects.get_or_create(name=entry['type']['name'])
                type_objs.append(type_obj)
            pokemon.types.set(type_objs)

        self.stdout.write('#%s %s' % (number, poke['name']))
