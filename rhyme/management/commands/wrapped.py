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
            tags
                untagged
                most frequent
                unique?
                people
                colors
                co-occurrence
        '''


        print(f"\n========== Acquired {year} ===========")
        songs = Song.list(album_filters=f"date_acquired<={year}&&date_acquired>={year}")

        albums = Album.list(album_filters=f"date_acquired<={year}&&date_acquired>={year}")
        non_mixes = albums.filter(is_mix=False).values_list("name")
        mixes = albums.filter(is_mix=True).values_list("name")
        print(f"{len(albums)}")
        print(f"\t{len(non_mixes)} real albums, including {non_mixes[:3]}")
        print(f"\t{len(mixes)} mixes, including {mixes[:3]}")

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

        self.print_artists(songs)

    def print_facet(self, songs, facet="rating"):
        print()
        total = len(songs)
        for i in [5, 4, 3, 2, 1, None]:
            count = songs.filter(**{facet: i}).count()
            percent = round(count * 100 / total)
            print(f"{facet} {i}: {percent}%")

    def print_artists(self, songs):
        print()
        artist_counts = Counter([song.artist.name for song in songs])
        print(f"{len(artist_counts)} artists")
        print("Artists:")
        for item in artist_counts.most_common():
            (artist, count) = item
            if count > 1:
                print(f"\t{artist}: {count}")
        unique = [artist for artist, count in artist_counts.items() if count == 1]
        print(f"{len(unique)} artists with a single song, including {unique[:3]}")
