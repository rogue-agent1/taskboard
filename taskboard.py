#!/usr/bin/env python3
"""taskboard - Terminal kanban board."""
import json, argparse, os, sys, time

DB = os.path.expanduser('~/.taskboard.json')

def load():
    if os.path.exists(DB):
        with open(DB) as f: return json.load(f)
    return {'columns': ['todo', 'doing', 'done'], 'tasks': [], 'next_id': 1}

def save(data):
    with open(DB, 'w') as f: json.dump(data, f, indent=2)

def main():
    p = argparse.ArgumentParser(description='Terminal kanban board')
    sub = p.add_subparsers(dest='cmd')
    
    ad = sub.add_parser('add', help='Add task')
    ad.add_argument('title')
    ad.add_argument('-c', '--column', default='todo')
    ad.add_argument('-t', '--tags', nargs='*', default=[])
    ad.add_argument('-p', '--priority', type=int, default=0, choices=[0,1,2,3])
    
    mv = sub.add_parser('move', help='Move task to column')
    mv.add_argument('id', type=int)
    mv.add_argument('column')
    
    rm = sub.add_parser('rm', help='Remove task')
    rm.add_argument('id', type=int)
    
    ls = sub.add_parser('list', help='List tasks')
    ls.add_argument('-c', '--column', help='Filter by column')
    ls.add_argument('-t', '--tag', help='Filter by tag')
    
    bd = sub.add_parser('board', help='Show kanban board')
    
    cl = sub.add_parser('clear', help='Clear done tasks')
    
    args = p.parse_args()
    if not args.cmd: args.cmd = 'board'
    
    data = load()
    
    if args.cmd == 'add':
        task = {'id': data['next_id'], 'title': args.title, 'column': args.column,
                'tags': args.tags, 'priority': args.priority, 'created': time.strftime('%Y-%m-%d %H:%M')}
        data['tasks'].append(task)
        data['next_id'] += 1
        save(data)
        print(f"Added #{task['id']}: {args.title} → [{args.column}]")
    
    elif args.cmd == 'move':
        for t in data['tasks']:
            if t['id'] == args.id:
                t['column'] = args.column
                save(data)
                print(f"Moved #{args.id} → [{args.column}]")
                return
        print(f"Task #{args.id} not found")
    
    elif args.cmd == 'rm':
        data['tasks'] = [t for t in data['tasks'] if t['id'] != args.id]
        save(data)
        print(f"Removed #{args.id}")
    
    elif args.cmd == 'clear':
        before = len(data['tasks'])
        data['tasks'] = [t for t in data['tasks'] if t['column'] != 'done']
        save(data)
        print(f"Cleared {before - len(data['tasks'])} done tasks")
    
    elif args.cmd in ('list', 'board'):
        tasks = data['tasks']
        if args.cmd == 'list' and hasattr(args, 'column') and args.column:
            tasks = [t for t in tasks if t['column'] == args.column]
        if args.cmd == 'list' and hasattr(args, 'tag') and args.tag:
            tasks = [t for t in tasks if args.tag in t.get('tags', [])]
        
        priority_sym = {0: ' ', 1: '!', 2: '!!', 3: '!!!'}
        
        if args.cmd == 'board':
            cols = data['columns']
            col_tasks = {c: [t for t in tasks if t['column'] == c] for c in cols}
            width = max(20, 78 // len(cols))
            
            # Header
            print('┌' + '┬'.join('─' * width for _ in cols) + '┐')
            print('│' + '│'.join(f" {c.upper():<{width-2}} " for c in cols) + '│')
            print('├' + '┼'.join('─' * width for _ in cols) + '┤')
            
            max_rows = max(len(v) for v in col_tasks.values()) if col_tasks else 0
            for i in range(max(max_rows, 1)):
                row = []
                for c in cols:
                    ct = col_tasks[c]
                    if i < len(ct):
                        t = ct[i]
                        pri = priority_sym.get(t.get('priority', 0), '')
                        tags = ' '.join(f'#{tg}' for tg in t.get('tags', []))
                        cell = f" #{t['id']} {pri}{t['title']}"
                        if tags: cell += f" {tags}"
                        row.append(f"{cell:<{width}}"[:width])
                    else:
                        row.append(' ' * width)
                print('│' + '│'.join(row) + '│')
            print('└' + '┴'.join('─' * width for _ in cols) + '┘')
            print(f"  {len(tasks)} tasks total")
        else:
            for t in sorted(tasks, key=lambda x: -x.get('priority', 0)):
                pri = priority_sym.get(t.get('priority', 0), '')
                tags = ' '.join(f'#{tg}' for tg in t.get('tags', []))
                print(f"  #{t['id']:<4} [{t['column']:<6}] {pri}{t['title']} {tags}")

if __name__ == '__main__':
    main()
