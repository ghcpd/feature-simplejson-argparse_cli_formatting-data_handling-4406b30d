r"""Command-line tool to validate and pretty-print JSON

Provides an enhanced CLI backed by :mod:`argparse` with support for
compact output, tab indentation, JSON Lines, and more.

Usage::

    $ echo '{"json":"obj"}' | python -m simplejson.tool
    {
        "json": "obj"
    }

    $ echo '{ 1.2:3.4}' | python -m simplejson.tool
    Expecting property name: line 1 column 2 (char 2)

    $ echo '{"b":2,"a":1}' | python -m simplejson.tool --compact
    {"a":1,"b":2}

    $ echo '{"id":1}\n{"id":2}' | python -m simplejson.tool --json-lines
    {
        "id": 1
    }
    {
        "id": 2
    }

"""
import argparse
import sys
import simplejson as json


def _build_parser():
    """Construct the argument parser for the CLI tool."""
    prog = 'python -m simplejson.tool'
    description = (
        'A simple command line interface for the simplejson module '
        'to validate and pretty-print JSON objects.'
    )
    parser = argparse.ArgumentParser(prog=prog, description=description)
    parser.add_argument(
        'infile', nargs='?', type=argparse.FileType('r'),
        default=sys.stdin,
        help='a JSON file to be validated or pretty-printed')
    parser.add_argument(
        'outfile', nargs='?', type=argparse.FileType('w'),
        default=sys.stdout,
        help='write the output of infile to outfile')
    parser.add_argument(
        '--sort-keys', action='store_true', default=True,
        help='sort the output of dictionaries alphabetically by key '
             '(default: true)')
    parser.add_argument(
        '--no-sort-keys', dest='sort_keys', action='store_false',
        help='disable sorting of dictionary keys')
    parser.add_argument(
        '--indent', default=4, type=int, metavar='N',
        help='number of spaces for indentation (default: 4)')
    parser.add_argument(
        '--tab', action='store_true', default=False,
        help='use tabs for indentation instead of spaces')
    parser.add_argument(
        '--no-ensure-ascii', dest='ensure_ascii', action='store_false',
        default=True,
        help='output non-ASCII characters un-escaped')
    parser.add_argument(
        '--json-lines', action='store_true', default=False,
        help='parse input as JSON Lines (newline-delimited JSON)')
    parser.add_argument(
        '--compact', action='store_true', default=False,
        help='produce compact JSON instead of pretty-printed output')
    return parser


def main():
    parser = _build_parser()
    args = parser.parse_args()

    # Determine indent string and separators for the chosen output mode.
    if args.compact:
        indent = None
        separators = json.COMPACT_SEPARATORS
    elif args.tab:
        indent = '\t'
        separators = json.DEFAULT_SEPARATORS
    else:
        indent = ' ' * args.indent
        separators = json.DEFAULT_SEPARATORS

    dump_kwargs = dict(
        sort_keys=args.sort_keys,
        indent=indent,
        separators=separators,
        use_decimal=True,
        ensure_ascii=args.ensure_ascii,
    )

    with args.infile as infile:
        try:
            if args.json_lines:
                objs = []
                for line in infile:
                    line = line.strip()
                    if line:
                        objs.append(json.loads(line, use_decimal=True))
            else:
                obj = json.load(infile,
                                object_pairs_hook=json.OrderedDict,
                                use_decimal=True)
        except ValueError:
            raise SystemExit(sys.exc_info()[1])

    with args.outfile as outfile:
        if args.json_lines:
            for item in objs:
                json.dump(item, outfile, **dump_kwargs)
                outfile.write('\n')
        else:
            json.dump(obj, outfile, **dump_kwargs)
            outfile.write('\n')


if __name__ == '__main__':
    main()
