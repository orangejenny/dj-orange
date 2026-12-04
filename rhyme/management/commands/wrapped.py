from collections import Counter, defaultdict
from functools import partial

from django.core.management.base import BaseCommand

from rhyme.models import Album, Artist, Song, Tag


class Command(BaseCommand):
    @property
    def help(self):
        return "Summary stats for a year of music. Optional comparison to another year."

    def add_arguments(self, parser):
        parser.add_argument('year', help="Year to summarize")

    def handle(self, *args, **options):
        year = int(options.get("year"))

        '''
            acquired
                albums vs mixes
            rated vs unrated
            mood
            energy
            rating
            tags
                most frequent
                unique?
                people
                colors
                co-occurrence
        '''


        print(f"\n========== Acquired {year} ===========")
        songs = Song.list(album_filters=f"date_acquired<={year}&&date_acquired>={year}")
        self.print_all_stats(songs)

        print(f"\n========== Tagged {year} ===========")
        songs = Song.list(song_filters=f"tag*={year}")
        self.print_all_stats(songs)

        '''
        last_year = year - 1
        last_year = input(f"Compare with year [{last_year}]? (q to quit) ") or last_year
        #print(f"\n========== {year} versus {last_year} ===========")

        print(f"\n========== {year} not {last_year} ===========")
        songs = Song.list(song_filters=f"tag*={year}&&tag!={last_year}")
        self.print_all_stats(songs)
        '''

    def print_all_stats(self, songs):
        print()
        print(f"Total songs: {len(songs)}")

        self.print_facet(songs, 'rating')
        self.print_facet(songs, 'mood')
        self.print_facet(songs, 'energy')

    def print_facet(self, songs, facet="rating"):
        print()
        total = len(songs)
        for i in [5, 4, 3, 2, 1, None]:
            count = songs.filter(**{facet: i}).count()
            percent = round(count * 100 / total)
            print(f"{facet} {i}: {percent}%")
