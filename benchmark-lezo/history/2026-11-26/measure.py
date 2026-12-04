"""Recompute the Lezo GitHub measurements from the dated public snapshot."""

import argparse
from collections import Counter
from datetime import datetime
import hashlib
from html import escape
import json
from pathlib import Path
import re
import statistics

HERE = Path(__file__).resolve().parent
SECTION_NAMES = {
    'MERGED': 'Злиті / Merged',
    'OPEN': 'Відкриті / Open',
    'CLOSED': 'Закриті без merge / Closed without merge',
}
CLOSURE_LABELS = {
    'integrated_as_commit': 'Фікс увійшов окремим комітом / Fix landed as a separate commit',
    'credited_in_merged_fix': 'Внесок відзначено у злитому фіксі / Credited in a merged fix',
    'merged_replacement': 'Злито інше рішення / Alternative fix merged',
    'author_closed': 'Закрив автор / Closed by author',
    'technical_objection': 'Технічні зауваження / Technical objections',
    'priority_tradeoff': 'Пріоритет або вартість підтримки / Priority or maintenance trade-off',
    'contribution_process': 'Правила внеску / Contribution process',
    'unexplained': 'Публічна причина невідома / Public reason unknown',
}


def seconds(start, end):
    elapsed = datetime.fromisoformat(end) - datetime.fromisoformat(start)
    assert elapsed.total_seconds() >= 0
    return int(elapsed.total_seconds())


def read_snapshot():
    raw = (HERE / 'snapshot.json').read_bytes()
    snapshot = json.loads(raw)
    rows = snapshot['pull_requests']
    urls = {row['url'] for row in rows}
    assert len(rows) == len(urls) == sum(snapshot['source']['graphql_public_external_counts'])
    observed = snapshot['observed_at_utc']
    for row in rows:
        assert row['state'] in SECTION_NAMES
        assert row['repository'].split('/')[0].lower() != snapshot['author'].lower()
        assert re.fullmatch(r'https://github[.]com/' + re.escape(row['repository']) + r'/pull/\d+', row['url'])
        seconds(row['created_at'], observed)
        if row['state'] == 'MERGED':
            assert re.fullmatch('[a-f0-9]{40}', row['merge_commit'] or '')
            seconds(row['created_at'], row['merged_at'])
            seconds(row['merged_at'], observed)
        else:
            assert row['merge_commit'] is None and row['merged_at'] is None
        if row['state'] == 'CLOSED':
            seconds(row['created_at'], row['closed_at'])
            seconds(row['closed_at'], observed)
            closure = row['closure']
            assert closure['kind'] in CLOSURE_LABELS, row['url']
            assert closure['uk'].strip() and closure['en'].strip(), row['url']
            assert closure['sources'] and all(
                url.startswith('https://github.com/') for url in closure['sources']
            ), row['url']
        else:
            assert 'closure' not in row, row['url']
    source = snapshot['source']
    assert source['rest_search_identities_matched'] is True
    assert source['previous_visible'] + source['new_submissions_since_previous'] - source['missing_from_both_listings_and_rest_404'] == len(rows)
    return snapshot, hashlib.sha256(raw).hexdigest()


def calculate(snapshot):
    rows = snapshot['pull_requests']
    by_url = {row['url']: row for row in rows}
    counts = Counter(row['state'] for row in rows)
    elapsed = [seconds(row['created_at'], row['merged_at']) for row in rows if row['state']=='MERGED']
    cohort_metrics = {}
    seen = set()
    for name, cohort in snapshot['cohorts'].items():
        urls = cohort['visible_prs']
        assert not seen.intersection(urls) and len(set(urls)) == len(urls)
        seen.update(urls)
        selected = [by_url[url] for url in urls]
        assert len(selected) + cohort['unavailable_count'] == cohort['historical_size']
        first, last = cohort['first_submission_utc'], cohort['last_submission_utc']
        assert all(first <= row['created_at'] <= last for row in selected)
        if not cohort['unavailable_count']:
            assert min(row['created_at'] for row in selected) == first
            assert max(row['created_at'] for row in selected) == last
        statuses = Counter(row['state'] for row in selected)
        cohort_metrics[name] = {
            'historical_count': cohort['historical_size'], 'visible_count': len(selected),
            'span_seconds': seconds(first, last), 'states': dict(sorted(statuses.items())),
            'unavailable_count': cohort['unavailable_count'],
        }
    return {
        'observed_at_utc': snapshot['observed_at_utc'],
        'visible_prs': len(rows), 'distinct_repositories': len({row['repository'] for row in rows}),
        'states': dict(sorted(counts.items())),
        'closure_outcomes': dict(sorted(Counter(
            row['closure']['kind'] for row in rows if row['state'] == 'CLOSED'
        ).items())),
        'submit_to_merge_seconds': {'min': min(elapsed), 'median': statistics.median(elapsed), 'max': max(elapsed)},
        'cohorts': cohort_metrics,
    }


def render_journal(snapshot, digest):
    metrics = calculate(snapshot)
    states = metrics['states']
    lines = [
        '# Журнал PR / PR journal', '', f"GitHub · {snapshot['observed_at_utc']}", '',
        f"{metrics['visible_prs']} публічні PR / public PRs · {metrics['distinct_repositories']} репозиторій / repositories", '',
        f"**{states['MERGED']} злиті / merged** · {states['OPEN']} відкриті / open · {states['CLOSED']} закриті без merge / closed without merge", '',
        '[До бенчмарку / Back to Lezo](README.md) · [Snapshot JSON](snapshot.json)', '',
        '[Що сталося після закриття / Closure outcomes](#closure-outcomes)', '',
        f'<!-- snapshot-sha256:{digest} -->', '',
    ]
    for state, heading in SECTION_NAMES.items():
        selected = [row for row in snapshot['pull_requests'] if row['state']==state]
        selected.sort(key=lambda row: row['merged_at'] or row['closed_at'] or row['created_at'], reverse=True)
        if state == 'CLOSED':
            lines.extend(['## Closure outcomes', '', f'### {heading} · {len(selected)}', ''])
            lines.extend(f'- {label} · {metrics["closure_outcomes"][kind]}'
                         for kind, label in CLOSURE_LABELS.items() if kind in metrics['closure_outcomes'])
            lines.extend(['', 'Пояснення й джерела для кожного PR наведено нижче.', ''])
        else:
            lines.extend([f'## {heading} · {len(selected)}', ''])
        for row in selected:
            created = row['created_at'].replace('T',' ').replace('Z','')
            final = row['merged_at'] or row['closed_at']
            title = escape(row['title']).replace('\n', ' ')
            title = title.translate(str.maketrans({'[': '&#91;', ']': '&#93;', '`': '&#96;'}))
            label = f"{row['repository']} #{row['url'].rsplit('/',1)[-1]}"
            details = f'Подано / Opened {created} UTC'
            if final:
                details += f" · {final.replace('T', ' ').replace('Z', '')} UTC"
            if state == 'MERGED':
                sha = row['merge_commit']
                details += f" · [merge commit](https://github.com/{row['repository']}/commit/{sha})"
            lines.extend([f"- **[{label}]({row['url']})** · {title}", f'  - {details}'])
            if state == 'CLOSED':
                closure = row['closure']
                links = ' · '.join(f'[{i}]({url})' for i, url in enumerate(closure['sources'], 1))
                lines.extend([f"  - {closure['uk']}", f"  - {closure['en']} · Джерела / Sources {links}"])
        lines.append('')
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--write', action='store_true', help='regenerate the PR journal')
    mode.add_argument('--check', action='store_true', help='check the journal against the snapshot')
    args = parser.parse_args()
    snapshot, digest = read_snapshot()
    metrics = calculate(snapshot)
    journal = HERE / 'PR_LOG.md'
    if args.write:
        journal.write_text(render_journal(snapshot,digest),encoding='utf-8')
    if args.check and journal.read_text(encoding='utf-8') != render_journal(snapshot,digest):
        parser.exit(1,'PR_LOG.md has drifted from snapshot.json\n')
    print(json.dumps(metrics,indent=2))


if __name__ == '__main__':
    main()
