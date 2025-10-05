#!/usr/bin/env python3
"""
Code Smell Detector - Command Line Interface
Usage: python main.py [options] <file_path>
"""

import argparse
import yaml
import sys
from pathlib import Path
from CodeSmellDetector import CodeSmellDetector, generate_report


def load_config(config_path: str = 'config.yaml') -> dict:
    """Load configuration from YAML file"""
    default_config = {
        'smells': {
            'LongMethod': {
                'enabled': True,
                'threshold': 40
            },
            'GodClass': {
                'enabled': True,
                'method_threshold': 10,
                'loc_threshold': 300,
                'field_threshold': 10
            },
            'LargeParameterList': {
                'enabled': True,
                'threshold': 5
            },
            'MagicNumbers': {
                'enabled': True,
                'threshold': 3,
                'ignore': [0, 1, -1, 2]
            },
            'DuplicatedCode': {
                'enabled': True,
                'min_lines': 5,
                'similarity': 0.8
            },
            'FeatureEnvy': {
                'enabled': True,
                'threshold': 4
            }
        }
    }
    
    try:
        if Path(config_path).exists():
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
                # Merge with defaults
                if config:
                    for smell, settings in default_config['smells'].items():
                        if smell not in config.get('smells', {}):
                            config.setdefault('smells', {})[smell] = settings
                    return config
    except Exception as e:
        print(f"Warning: Could not load config file: {e}")
        print("Using default configuration.")
    
    return default_config


def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description='Code Smell Detector - Analyze Python code for common code smells',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run all enabled smells from config
  python main.py SmellyCode.py
  
  # Run only specific smells
  python main.py --only LongMethod,GodClass SmellyCode.py
  
  # Run all except specific smells
  python main.py --exclude MagicNumbers SmellyCode.py
  
  # Use custom config file
  python main.py --config config.yaml SmellyCode.py
  
  # Save report to file
  python main.py --output report.txt SmellyCode.py
        """
    )
    
    parser.add_argument('file', type=str, help='Path to Python file to analyze')
    parser.add_argument('--config', type=str, default='config.yaml',
                       help='Path to config file (default: config.yaml)')
    parser.add_argument('--only', type=str,
                       help='Comma-separated list of smells to check (overrides config)')
    parser.add_argument('--exclude', type=str,
                       help='Comma-separated list of smells to exclude (overrides config)')
    parser.add_argument('--output', '-o', type=str,
                       help='Output file for report (default: stdout)')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Verbose output')
    
    return parser.parse_args()


def apply_cli_overrides(config: dict, args) -> dict:
    """Apply CLI arguments to override config settings"""
    all_smells = ['LongMethod', 'GodClass', 'LargeParameterList', 
                 'MagicNumbers', 'DuplicatedCode', 'FeatureEnvy']
    
    # Handle --only flag (highest precedence)
    if args.only:
        smell_list = [s.strip() for s in args.only.split(',')]
        # Disable all smells first
        for smell in all_smells:
            if smell in config['smells']:
                config['smells'][smell]['enabled'] = False
        # Enable only specified smells
        for smell in smell_list:
            if smell in config['smells']:
                config['smells'][smell]['enabled'] = True
            else:
                print(f"Warning: Unknown smell '{smell}' in --only flag")
    
    # Handle --exclude flag
    elif args.exclude:
        smell_list = [s.strip() for s in args.exclude.split(',')]
        for smell in smell_list:
            if smell in config['smells']:
                config['smells'][smell]['enabled'] = False
            else:
                print(f"Warning: Unknown smell '{smell}' in --exclude flag")
    
    return config


def main():
    """Main entry point"""
    args = parse_arguments()
    
    # Check if file exists
    if not Path(args.file).exists():
        print(f"Error: File '{args.file}' not found!")
        sys.exit(1)
    
    # Load configuration
    if args.verbose:
        print(f"Loading configuration from {args.config}...")
    
    config = load_config(args.config)
    
    # Apply CLI overrides
    config = apply_cli_overrides(config, args)
    
    # Get active smells
    active_smells = {smell for smell, cfg in config['smells'].items() 
                    if cfg.get('enabled', True)}
    
    if args.verbose:
        print(f"Active smells: {', '.join(sorted(active_smells))}")
        print(f"Analyzing {args.file}...")
    
    # Run detector
    detector = CodeSmellDetector(config)
    reports = detector.analyze_file(args.file)
    
    # Generate report
    report_text = generate_report(reports, active_smells)
    
    # Output report
    if args.output:
        with open(args.output, 'w') as f:
            f.write(report_text)
        print(f"\nReport saved to {args.output}")
        print(f"Total issues found: {len(reports)}")
    else:
        print(report_text)
    
    # Exit with appropriate code
    sys.exit(0 if len(reports) == 0 else 1)


if __name__ == '__main__':
    main()