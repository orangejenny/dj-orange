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
        parser.add_argument('other_years', help="Comparison year", nargs="*")

    def handle(self, *args, **options):
        self.year = int(options.get("year"))
        other_years = [int(y) for y in options.get("other_years")]

        print(f"\n========== Acquired {self.year} ===========")
        songs = Song.list(album_filters=f"date_acquired<={self.year}&&date_acquired>={self.year}")

        albums = Album.list(album_filters=f"date_acquired<={self.year}&&date_acquired>={self.year}")
        non_mixes = albums.filter(is_mix=False).values_list("name")
        mixes = albums.filter(is_mix=True).values_list("name")
        print(f"{len(albums)}")
        print(f"\t{len(non_mixes)} real albums, including {non_mixes[:3]}")
        print(f"\t{len(mixes)} mixes, including {mixes[:3]}")

        self.print_all_stats(songs)

        print(f"\n========== Tagged {self.year} ===========")
        songs = Song.list(song_filters=f"tag*={self.year}")
        self.print_all_stats(songs)

        for other_year in other_years:
            print(f"\n========== {self.year} not {other_year} ===========")
            songs = Song.list(song_filters=f"tag*={self.year}&&tag!={other_year}")
            self.print_all_stats(songs)

    def print_all_stats(self, songs):
        print()
        print(f"Total songs: {len(songs)}")

        self.print_facet(songs, 'rating')
        self.print_facet(songs, 'mood')
        self.print_facet(songs, 'energy')

        self.print_times(songs)

        self.print_artists(songs)

        self.print_years(songs)

        self.print_seasons(songs)

        self.print_tags(songs)

    def print_facet(self, songs, facet="rating"):
        print()
        total = len(songs)
        for i in [5, 4, 3, 2, 1, None]:
            count = songs.filter(**{facet: i}).count()
            if count:
                percent = round(count * 100 / total)
                print(f"{facet} {i}: {percent}%")

    def print_times(self, songs):
        print()
        min = songs[0]
        max = songs[0]

        for song in songs:
            if song.time < min.time:
                min = song
            if song.time > max.time:
                max = song

        print(f"Shortest song: {min.name} ({min.artist})")
        print(f"Longest song: {max.name} ({max.artist})")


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

    def print_years(self, songs):
        print()
        total = len(songs)
        counts = defaultdict(lambda: 0)
        for song in songs:
            if song.year:
                decade = str(song.year)[:3] + '0'
                counts[decade] += 1

        for decade, count in counts.items():
            percent = round(count * 100 / total)
            print(f"{decade}s: {percent}%")

    def print_seasons(self, songs):
        print()
        total = len(songs)
        counts = defaultdict(lambda: 0)
        seasons = ['winter', 'spring', 'summer', 'autumn']
        for song in songs:
            for season in seasons:
                if season in song.tags():
                    counts[season] += 1

        for season, count in counts.items():
            percent = round(count * 100 / total)
            print(f"{season}: {percent}%")

    def print_tags(self, songs):
        print()

        tag_counts = defaultdict(lambda: 0)
        untagged_count = 0
        for song in songs:
            if song.tags():
                for t in song.tags():
                    tag_counts[t] += 1
            else:
                untagged_count += 1

        percent = round(untagged_count * 100 / songs.count())
        if untagged_count:
            print(f"Untagged songs: {untagged_count} ({percent}%)")

        tag_counts = Counter(tag_counts)
        print("Frequent tags:")
        for tag, count in tag_counts.most_common(8):
            print(f"\t{tag}: {count}")

        self._print_tag_category(tag_counts, "colors")
        self._print_tag_category(tag_counts, "people")

    def _print_tag_category(self, tag_counts, category="colors"):
        print()

        canon = [t.name for t in Tag.objects.filter(category=category)]
        print(f"{category[0].upper()}{category[1:]}:")
        for tag, count in tag_counts.most_common():
            if tag in canon:
                print(f"\t{tag}: {count}")
