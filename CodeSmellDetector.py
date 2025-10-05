"""
Code Smell Detector
Detects common code smells in Python source code.
"""

import ast
import re
import difflib
from typing import List, Dict, Set
from collections import defaultdict
from dataclasses import dataclass


@dataclass
class SmellReport:
    """Represents a detected code smell"""
    smell_type: str
    file_path: str
    line_start: int
    line_end: int
    severity: str
    message: str
    details: Dict = None


class CodeSmellDetector:
    """Main detector class for identifying code smells"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.reports: List[SmellReport] = []
        
    def analyze_file(self, file_path: str) -> List[SmellReport]:
        """Analyze a Python file for code smells"""
        self.reports = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                source_code = f.read()
                lines = source_code.split('\n')
        except Exception as e:
            print(f"Error reading file {file_path}: {e}")
            return []
        
        try:
            tree = ast.parse(source_code)
        except SyntaxError as e:
            print(f"Syntax error in {file_path}: {e}")
            return []
        
        # Run enabled detectors
        enabled_smells = self._get_enabled_smells()
        
        if 'LongMethod' in enabled_smells:
            self._detect_long_methods(tree, file_path, lines)
        
        if 'GodClass' in enabled_smells:
            self._detect_god_class(tree, file_path, lines)

        if 'LargeParameterList' in enabled_smells:
            self._detect_large_parameter_list(tree, file_path)
        
        if 'MagicNumbers' in enabled_smells:
            self._detect_magic_numbers(tree, file_path, source_code)
        
        if 'DuplicatedCode' in enabled_smells:
            self._detect_duplicated_code(file_path, lines)
        
        if 'FeatureEnvy' in enabled_smells:
            self._detect_feature_envy(tree, file_path, source_code)
        
        return self.reports
    
    def _get_enabled_smells(self) -> Set[str]:
        """Determine which smells are enabled based on config"""
        all_smells = {'LongMethod', 'GodClass', 'LargeParameterList', 
                      'MagicNumbers', 'DuplicatedCode', 'FeatureEnvy'}
        
        enabled = {s for s, cfg in self.config.get('smells', {}).items() if cfg.get('enabled', True)}
        return enabled or all_smells
    
    # ---------------- LONG METHOD ---------------- #
    def _detect_long_methods(self, tree: ast.AST, file_path: str, lines: List[str]):
        threshold = self.config.get('smells', {}).get('LongMethod', {}).get('threshold', 40)
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                start_line = node.lineno
                end_line = getattr(node, 'end_lineno', node.lineno + 1)
                actual_lines = sum(
                    1 for i in range(start_line - 1, end_line)
                    if i < len(lines) and lines[i].strip() and not lines[i].strip().startswith('#')
                )
                if actual_lines > threshold:
                    self.reports.append(SmellReport(
                        smell_type='LongMethod',
                        file_path=file_path,
                        line_start=start_line,
                        line_end=end_line,
                        severity='Medium',
                        message=f"Method '{node.name}' is too long ({actual_lines} lines, threshold: {threshold})",
                        details={'actual_lines': actual_lines, 'threshold': threshold}
                    ))

    # ---------------- GOD CLASS ---------------- #
    def _detect_god_class(self, tree: ast.AST, file_path: str, lines: List[str]):
        """Detect God Classes based on method count, field count, and LOC"""
        method_threshold = self.config.get('smells', {}).get('GodClass', {}).get('method_threshold', 5)
        loc_threshold = self.config.get('smells', {}).get('GodClass', {}).get('loc_threshold', 100)
        field_threshold = self.config.get('smells', {}).get('GodClass', {}).get('field_threshold', 3)
        min_violations = self.config.get('smells', {}).get('GodClass', {}).get('min_violations', 1)  # Allow config

        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                # Count methods
                methods = [n for n in node.body if isinstance(n, ast.FunctionDef)]
                method_count = len(methods)

                # Count fields (from __init__ only)
                field_count = 0
                for item in node.body:
                    if isinstance(item, ast.FunctionDef) and item.name == '__init__':
                        for stmt in ast.walk(item):
                            if isinstance(stmt, ast.Assign):
                                for target in stmt.targets:
                                    if isinstance(target, ast.Attribute) and isinstance(target.value, ast.Name) and target.value.id == 'self':
                                        field_count += 1

                # Count actual LOC
                start_line = node.lineno
                end_line = getattr(node, 'end_lineno', node.lineno + 1)
                actual_lines = sum(
                    1 for i in range(start_line - 1, end_line)
                    if i < len(lines) and lines[i].strip() and not lines[i].strip().startswith('#')
                )

                # Print class metrics for debugging
                print(f"DEBUG: Class '{node.name}' -> Methods: {method_count}, Fields: {field_count}, LOC: {actual_lines}")

                # Check violations
                violation_flags = [
                    method_count > method_threshold,
                    field_count > field_threshold,
                    actual_lines > loc_threshold
                ]

                violations = []
                if method_count > method_threshold:
                    violations.append(f"{method_count} methods (threshold: {method_threshold})")
                if field_count > field_threshold:
                    violations.append(f"{field_count} fields (threshold: {field_threshold})")
                if actual_lines > loc_threshold:
                    violations.append(f"{actual_lines} LOC (threshold: {loc_threshold})")

                # Trigger if at least `min_violations` thresholds are exceeded
                if sum(violation_flags) >= min_violations:
                    self.reports.append(SmellReport(
                        smell_type='GodClass',
                        file_path=file_path,
                        line_start=start_line,
                        line_end=end_line,
                        severity='High',
                        message=f"Class '{node.name}' is a God Class: {', '.join(violations)}",
                        details={'methods': method_count, 'fields': field_count, 'loc': actual_lines}
                    ))

    # ---------------- LARGE PARAMETER LIST ---------------- #
    def _detect_large_parameter_list(self, tree: ast.AST, file_path: str):
        threshold = self.config.get('smells', {}).get('LargeParameterList', {}).get('threshold', 5)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                params = node.args.args
                param_count = len(params)
                if params and params[0].arg in ('self', 'cls'):
                    param_count -= 1
                if param_count > threshold:
                    self.reports.append(SmellReport(
                        smell_type='LargeParameterList',
                        file_path=file_path,
                        line_start=node.lineno,
                        line_end=getattr(node, 'end_lineno', node.lineno + 1),
                        severity='Medium',
                        message=f"Function '{node.name}' has too many parameters ({param_count}, threshold: {threshold})",
                        details={'param_count': param_count}
                    ))

    # ---------------- MAGIC NUMBERS ---------------- #
    def _detect_magic_numbers(self, tree: ast.AST, file_path: str, source_code: str):
        ignore_numbers = self.config.get('smells', {}).get('MagicNumbers', {}).get('ignore', [0, 1, -1, 2])
        threshold = self.config.get('smells', {}).get('MagicNumbers', {}).get('threshold', 3)
        magic_numbers = defaultdict(list)
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
                if node.value not in ignore_numbers:
                    magic_numbers[node.value].append(node.lineno)
        
        for number, lines_ in magic_numbers.items():
            if len(lines_) >= threshold:
                self.reports.append(SmellReport(
                    smell_type='MagicNumbers',
                    file_path=file_path,
                    line_start=min(lines_),
                    line_end=max(lines_),
                    severity='Low',
                    message=f"Magic number {number} appears {len(lines_)} times (threshold: {threshold})",
                    details={'number': number, 'occurrences': len(lines_)}
                ))

    # ---------------- DUPLICATED CODE ---------------- #
    # ---------------- DUPLICATED CODE ---------------- #
    def _detect_duplicated_code(self, file_path: str, lines: List[str]):
        min_lines = self.config.get('smells', {}).get('DuplicatedCode', {}).get('min_lines', 3)
        similarity_threshold = self.config.get('smells', {}).get('DuplicatedCode', {}).get('similarity', 0.6)

        clean_lines = []
        for i, line in enumerate(lines):
            stripped = re.sub(r'#.*', '', line).strip()
            if stripped:
                clean_lines.append((i + 1, stripped))

        # Create larger code blocks for better grouping
        block_size = min_lines + 2  # Use slightly larger blocks for better detection
        windows = []
        for i in range(len(clean_lines) - block_size + 1):
            start_line = clean_lines[i][0]
            end_line = clean_lines[i + block_size - 1][0]
            snippet = '\n'.join([l[1] for l in clean_lines[i:i + block_size]])
            normalized = self._normalize_code(snippet)
            windows.append({
                'start': start_line, 
                'end': end_line, 
                'code': normalized, 
                'index': i,
                'original_lines': clean_lines[i:i + block_size]
            })

        # Find all similar blocks using a clustering approach
        similar_groups = []
        processed_indices = set()
        
        for i, w1 in enumerate(windows):
            if i in processed_indices:
                continue
                
            # Find all blocks similar to w1
            similar_blocks = [w1]
            processed_indices.add(i)
            
            for j, w2 in enumerate(windows[i + 1:], i + 1):
                if j in processed_indices:
                    continue
                    
                # Check if blocks are too close (likely overlapping)
                if abs(w1['start'] - w2['start']) < block_size:
                    continue
                    
                ratio = difflib.SequenceMatcher(None, w1['code'], w2['code']).ratio()
                if ratio >= similarity_threshold:
                    similar_blocks.append(w2)
                    processed_indices.add(j)
            
            # Only keep groups with at least 2 similar blocks
            if len(similar_blocks) >= 2:
                similar_groups.append(similar_blocks)

        # Merge overlapping groups and report
        merged_groups = self._merge_duplicate_groups(similar_groups)
        
        for group in merged_groups:
            if len(group) >= 2:
                # Get all unique line ranges
                line_ranges = set()
                for block in group:
                    line_ranges.add((block['start'], block['end']))
                
                # Calculate average similarity
                total_similarity = 0
                pair_count = 0
                for i in range(len(group)):
                    for j in range(i + 1, len(group)):
                        ratio = difflib.SequenceMatcher(None, group[i]['code'], group[j]['code']).ratio()
                        total_similarity += ratio
                        pair_count += 1
                
                avg_similarity = total_similarity / pair_count if pair_count > 0 else 0
                
                # Format the locations
                locations = sorted(line_ranges, key=lambda x: x[0])
                location_str = ", ".join([f"lines {start}-{end}" for start, end in locations])
                
                self.reports.append(SmellReport(
                    smell_type='DuplicatedCode',
                    file_path=file_path,
                    line_start=locations[0][0],
                    line_end=locations[0][1],
                    severity='Medium',
                    message=f"Duplicated code detected in {len(locations)} locations: {location_str} (similarity: {avg_similarity:.2f})",
                    details={
                        'blocks': locations,
                        'similarity': avg_similarity,
                        'block_count': len(locations)
                    }
                ))

    def _merge_duplicate_groups(self, groups):
        """Merge groups that share common blocks"""
        if not groups:
            return []
        
        # Create a union-find structure to merge overlapping groups
        parent = {}
        
        def find(x):
            if parent[x] != x:
                parent[x] = find(parent[x])
            return parent[x]
        
        def union(x, y):
            parent[find(x)] = find(y)
        
        # Initialize union-find
        for i in range(len(groups)):
            parent[i] = i
        
        # Merge groups that share any common block
        for i in range(len(groups)):
            for j in range(i + 1, len(groups)):
                # Check if groups share any overlapping line ranges
                group_i_blocks = set((block['start'], block['end']) for block in groups[i])
                group_j_blocks = set((block['start'], block['end']) for block in groups[j])
                
                # Merge if they share any common blocks or have overlapping ranges
                should_merge = False
                for block_i in group_i_blocks:
                    for block_j in group_j_blocks:
                        # Check if blocks overlap or are adjacent
                        if (block_i[0] <= block_j[1] + 5 and block_j[0] <= block_i[1] + 5):
                            should_merge = True
                            break
                    if should_merge:
                        break
                
                if should_merge:
                    union(i, j)
        
        # Collect merged groups
        merged_groups = defaultdict(list)
        for i in range(len(groups)):
            root = find(i)
            merged_groups[root].extend(groups[i])
        
        # Remove duplicates and return
        result = []
        for group in merged_groups.values():
            # Remove duplicate blocks
            unique_blocks = []
            seen_blocks = set()
            for block in group:
                block_id = (block['start'], block['end'])
                if block_id not in seen_blocks:
                    seen_blocks.add(block_id)
                    unique_blocks.append(block)
            result.append(unique_blocks)
        
        return result

    def _normalize_code(self, code: str) -> str:
        code = re.sub(r'".*?"', '"STR"', code)
        code = re.sub(r"'.*?'", "'STR'", code)
        code = re.sub(r'\b\d+\b', 'NUM', code)
        code = re.sub(r'\s+', ' ', code)
        return code.strip()

    # ---------------- FEATURE ENVY ---------------- #
    def _detect_feature_envy(self, tree: ast.AST, file_path: str, source_code: str):
        threshold = self.config.get('smells', {}).get('FeatureEnvy', {}).get('threshold', 3)

        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                class_name = node.name
                
                for method in node.body:
                    if isinstance(method, ast.FunctionDef):
                        # Skip __init__ and other special methods as they often need to access other objects
                        if method.name.startswith('__') and method.name.endswith('__'):
                            continue
                        
                        # Track accesses to each foreign object
                        foreign_accesses = defaultdict(int)
                        
                        # Standard library modules and common names to exclude
                        excluded_names = {
                            # Built-in functions and types
                            'print', 'len', 'range', 'enumerate', 'zip', 'map', 'filter', 
                            'isinstance', 'hasattr', 'getattr', 'setattr', 'type', 'dir',
                            'str', 'int', 'float', 'list', 'dict', 'set', 'tuple', 'bool',
                            
                            # Common module names
                            'datetime', 'os', 'sys', 're', 'json', 'math', 'random', 'time',
                            'collections', 'itertools', 'functools', 'pathlib', 'logging',
                            
                            # Common variable names
                            'i', 'j', 'k', 'x', 'y', 'z', 'n', 'idx', 'index', 'item', 'elem',
                            'result', 'output', 'input', 'temp', 'tmp', 'var', 'val', 'value'
                        }

                        def count_foreign_accesses(node):
                            """Recursively count foreign object accesses in the method"""
                            if isinstance(node, ast.Attribute):
                                # Get the full attribute chain
                                parts = []
                                current = node
                                while isinstance(current, ast.Attribute):
                                    parts.insert(0, current.attr)
                                    current = current.value
                                
                                if isinstance(current, ast.Name):
                                    root_obj = current.id
                                    full_path = '.'.join([root_obj] + parts)
                                    
                                    # Case 1: Direct access to non-self, non-excluded object
                                    if (root_obj != 'self' and 
                                        root_obj not in excluded_names and 
                                        not root_obj.startswith('_')):
                                        foreign_accesses[root_obj] += 1
                                    
                                    # Case 2: Access through self to another object (self.other.attribute)
                                    elif (root_obj == 'self' and 
                                          len(parts) >= 2 and 
                                          parts[0] not in excluded_names and
                                          not parts[0].startswith('_')):
                                        # Count access to foreign object through self
                                        foreign_obj = parts[0]
                                        foreign_accesses[f"self.{foreign_obj}"] += 1
                            
                            # Also check function calls on foreign objects
                            elif isinstance(node, ast.Call):
                                if isinstance(node.func, ast.Attribute):
                                    # This is a method call on some object
                                    attr_node = node.func
                                    parts = []
                                    current = attr_node
                                    while isinstance(current, ast.Attribute):
                                        parts.insert(0, current.attr)
                                        current = current.value
                                    
                                    if isinstance(current, ast.Name):
                                        root_obj = current.id
                                        
                                        # Count calls on foreign objects
                                        if (root_obj != 'self' and 
                                            root_obj not in excluded_names and 
                                            not root_obj.startswith('_')):
                                            foreign_accesses[root_obj] += 1
                                        
                                        # Count calls on objects accessed through self
                                        elif (root_obj == 'self' and 
                                              len(parts) >= 1 and 
                                              parts[0] not in excluded_names and
                                              not parts[0].startswith('_')):
                                            foreign_obj = parts[0]
                                            foreign_accesses[f"self.{foreign_obj}"] += 1

                        # Walk through all nodes in the method and count foreign accesses
                        for stmt in ast.walk(method):
                            count_foreign_accesses(stmt)

                        # Report Feature Envy for any object accessed >= threshold times
                        for obj, count in foreign_accesses.items():
                            if count >= threshold:
                                # Calculate method lines for context
                                start_line = method.lineno
                                end_line = getattr(method, 'end_lineno', method.lineno)
                                
                                self.reports.append(SmellReport(
                                    smell_type='FeatureEnvy',
                                    file_path=file_path,
                                    line_start=start_line,
                                    line_end=end_line,
                                    severity='Medium',
                                    message=f"Method '{class_name}.{method.name}' is overly interested in '{obj}' ({count} accesses, threshold: {threshold})",
                                    details={
                                        'method': method.name, 
                                        'class': class_name, 
                                        'envied_object': obj, 
                                        'access_count': count,
                                        'threshold': threshold
                                    }
                                ))


# ---------------- REPORT GENERATOR ---------------- #
def generate_report(reports: List[SmellReport], active_smells: Set[str]) -> str:
    lines = []
    lines.append("=" * 80)
    lines.append("CODE SMELL DETECTION REPORT")
    lines.append("=" * 80)
    lines.append(f"\nActive Smells: {', '.join(sorted(active_smells))}")
    lines.append(f"Total Issues: {len(reports)}\n")
    
    if not reports:
        lines.append("No smells detected ✓")
        lines.append("=" * 80)
        return '\n'.join(lines)
    
    grouped = defaultdict(list)
    for r in reports:
        grouped[r.smell_type].append(r)
    
    for smell, rs in grouped.items():
        lines.append(f"\n{smell} ({len(rs)} issue(s))")
        lines.append("-" * 80)
        for r in rs:
            lines.append(f"  Lines {r.line_start}-{r.line_end}: {r.message}")
    
    lines.append("=" * 80)
    return '\n'.join(lines)
