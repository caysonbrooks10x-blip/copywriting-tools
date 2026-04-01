#!/usr/bin/env python3
"""
Command-line interface for the copywriting tools suite.
"""

import argparse
import sys
import json
from copywriter import create_engine, OLLAMA_AVAILABLE


def print_section(title):
    print(f"\n{'='*60}")
    print(f" {title}")
    print('='*60)


def cmd_headline(args):
    engine = create_engine(model=args.model)
    for i in range(args.count):
        headline = engine.generate_copy('headline', style=args.style)
        if args.json:
            print(json.dumps({'headline': headline, 'style': args.style}))
        else:
            print(f"  {i+1}. {headline}")


def cmd_email(args):
    engine = create_engine(model=args.model)
    print_section("EMAIL SUBJECT LINES")
    subjects = engine.generate_copy('email_subject', topic=args.topic)
    if args.json:
        print(json.dumps({'subjects': subjects.split('\n') if '\n' in subjects else [subjects]}))
    else:
        print(subjects)


def cmd_landing(args):
    engine = create_engine(model=args.model)
    copy = engine.rule_engine.generate_full_landing_copy()
    
    if args.json:
        print(json.dumps(copy, indent=2))
    else:
        print_section("LANDING PAGE COPY")
        print(f"\nHEADLINE:\n{copy['headline']}")
        print(f"\nSUBHEADLINE:\n{copy['subheadline']}")
        print(f"\nHERO DESCRIPTION:\n{copy['hero_description']}")
        print("\nKEY BENEFITS:")
        for i, b in enumerate(copy['benefits'], 1):
            print(f"  {i}. {b}")
        print(f"\nPRIMARY CTA: {copy['cta_primary']}")
        print(f"SECONDARY CTA: {copy['cta_secondary']}")
        print(f"\nSOCIAL PROOF: {copy['social_proof']}")


def cmd_social(args):
    engine = create_engine(model=args.model)
    print_section(f"{args.platform.upper()} POSTS")
    for i in range(args.count):
        post = engine.generate_copy('social_post', platform=args.platform, topic=args.topic)
        if args.json:
            print(json.dumps({'post': post, 'platform': args.platform}))
        else:
            print(f"\n--- Post {i+1} ---")
            print(post)


def cmd_product(args):
    engine = create_engine(model=args.model)
    print_section("PRODUCT DESCRIPTION")
    desc = engine.generate_copy('product_description', product=args.name, audience=args.audience)
    if args.json:
        print(json.dumps({'description': desc}))
    else:
        print(desc)


def cmd_all(args):
    engine = create_engine(model=args.model)
    
    print_section("HEADLINE")
    print(engine.generate_copy('headline'))
    
    print_section("EMAIL SUBJECT LINES")
    print(engine.generate_copy('email_subject'))
    
    print_section("PRODUCT DESCRIPTION")
    print(engine.generate_copy('product_description'))
    
    print_section("SOCIAL POSTS")
    for platform in ['twitter', 'linkedin']:
        print(f"\n[{platform.upper()}]")
        print(engine.generate_copy('social_post', platform=platform))


def main():
    parser = argparse.ArgumentParser(
        description='AI-Powered Copywriting Tools Suite',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s headline --count 5
  %(prog)s email --topic "new feature launch"
  %(prog)s landing
  %(prog)s social --platform linkedin --count 3
  %(prog)s all

Status: {} Ollama available
        """.format("✓" if OLLAMA_AVAILABLE else "✗")
    )
    
    parser.add_argument('--model', default='llama3.2', help='Ollama model to use')
    parser.add_argument('--json', action='store_true', help='Output as JSON')
    
    subparsers = parser.add_subparsers(dest='command', help='Copy type to generate')
    
    # Headline command
    p_headline = subparsers.add_parser('headline', help='Generate headlines')
    p_headline.add_argument('--count', type=int, default=3, help='Number of headlines')
    p_headline.add_argument('--style', choices=['direct', 'question', 'how', 'announcement'],
                          default='direct', help='Headline style')
    
    # Email command
    p_email = subparsers.add_parser('email', help='Generate email subject lines')
    p_email.add_argument('--topic', default='our latest update', help='Email topic')
    
    # Landing page command
    p_landing = subparsers.add_parser('landing', help='Generate landing page copy')
    
    # Social command
    p_social = subparsers.add_parser('social', help='Generate social media posts')
    p_social.add_argument('--platform', choices=['twitter', 'linkedin', 'facebook'],
                         default='twitter', help='Social platform')
    p_social.add_argument('--topic', default='our product', help='Post topic')
    p_social.add_argument('--count', type=int, default=3, help='Number of posts')
    
    # Product description command
    p_product = subparsers.add_parser('product', help='Generate product description')
    p_product.add_argument('--name', default='ProFlow', help='Product name')
    p_product.add_argument('--audience', default='professionals', help='Target audience')
    
    # All command
    subparsers.add_parser('all', help='Generate all copy types')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # Route to command handler
    commands = {
        'headline': cmd_headline,
        'email': cmd_email,
        'landing': cmd_landing,
        'social': cmd_social,
        'product': cmd_product,
        'all': cmd_all,
    }
    
    commands[args.command](args)


if __name__ == '__main__':
    main()
