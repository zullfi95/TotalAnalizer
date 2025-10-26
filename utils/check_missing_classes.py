#!/usr/bin/env python3
"""
Скрипт для проверки отсутствующих CSS классов
"""

import re
import os
from pathlib import Path

def extract_classes_from_file(file_path):
    """Извлечь все className из файла"""
    classes = set()
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Найти все className="..." и className={`...`}
        patterns = [
            r'className="([^"]*)"',
            r'className={`([^`]*)`}',
            r'className=\{`([^`]*)`\}'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                # Разделить по пробелам и добавить отдельные классы
                for cls in match.split():
                    # Убрать условные операторы и скобки
                    cls = re.sub(r'[${}]', '', cls)
                    if cls and not cls.startswith('$'):
                        classes.add(cls)
                        
    except Exception as e:
        print(f"Ошибка чтения файла {file_path}: {e}")
    
    return classes

def extract_css_classes_from_file(file_path):
    """Извлечь все CSS классы из файла"""
    classes = set()
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Найти все .class-name { ... }
        pattern = r'\.([a-zA-Z0-9_-]+(?:\/[a-zA-Z0-9_-]+)?(?:\:[a-zA-Z0-9_-]+)?)'
        matches = re.findall(pattern, content)
        
        for match in matches:
            # Убрать псевдоклассы и модификаторы для базового класса
            base_class = match.split(':')[0].split('/')[0]
            classes.add(base_class)
            classes.add(match)  # Также добавить полный класс
            
    except Exception as e:
        print(f"Ошибка чтения CSS файла {file_path}: {e}")
    
    return classes

def check_missing_classes():
    """Проверить отсутствующие классы"""
    print("Проверка отсутствующих CSS классов")
    print("=" * 60)
    
    # Найти все TSX файлы
    tsx_files = []
    for root, dirs, files in os.walk('frontend/src'):
        for file in files:
            if file.endswith('.tsx'):
                tsx_files.append(os.path.join(root, file))
    
    # Извлечь все классы из TSX файлов
    all_tsx_classes = set()
    for file_path in tsx_files:
        classes = extract_classes_from_file(file_path)
        all_tsx_classes.update(classes)
        print(f"Файл {file_path}: {len(classes)} классов")
    
    print(f"\nВсего уникальных классов в TSX: {len(all_tsx_classes)}")
    
    # Извлечь все классы из CSS файла
    css_file = 'frontend/src/App.css'
    css_classes = extract_css_classes_from_file(css_file)
    print(f"CSS файл {css_file}: {len(css_classes)} классов")
    
    # Найти отсутствующие классы
    missing_classes = all_tsx_classes - css_classes
    
    print(f"\nОтсутствующие классы ({len(missing_classes)}):")
    for cls in sorted(missing_classes):
        print(f"   - {cls}")
    
    # Найти неиспользуемые CSS классы
    unused_classes = css_classes - all_tsx_classes
    print(f"\nНеиспользуемые CSS классы ({len(unused_classes)}):")
    for cls in sorted(list(unused_classes)[:20]):  # Показать первые 20
        print(f"   - {cls}")
    if len(unused_classes) > 20:
        print(f"   ... и еще {len(unused_classes) - 20}")
    
    # Статистика
    print(f"\nСтатистика:")
    print(f"   Есть стили: {len(all_tsx_classes - missing_classes)}")
    print(f"   Нет стилей: {len(missing_classes)}")
    print(f"   Покрытие: {((len(all_tsx_classes - missing_classes)) / len(all_tsx_classes) * 100):.1f}%")
    
    return missing_classes

def generate_missing_css(missing_classes):
    """Сгенерировать CSS для отсутствующих классов"""
    if not missing_classes:
        print("\nВсе классы имеют стили!")
        return
    
    print(f"\nГенерируем CSS для {len(missing_classes)} отсутствующих классов:")
    print("=" * 60)
    
    # Группировать классы по типам
    color_classes = []
    size_classes = []
    layout_classes = []
    other_classes = []
    
    for cls in missing_classes:
        if any(color in cls for color in ['text-', 'bg-', 'border-']):
            color_classes.append(cls)
        elif any(size in cls for size in ['w-', 'h-', 'p-', 'm-', 'text-']):
            size_classes.append(cls)
        elif any(layout in cls for layout in ['flex', 'grid', 'space-', 'gap-']):
            layout_classes.append(cls)
        else:
            other_classes.append(cls)
    
    # Генерировать CSS
    css_output = []
    
    if color_classes:
        css_output.append("/* Color classes */")
        for cls in sorted(color_classes):
            css_output.append(f".{cls} {{ /* TODO: Add styles */ }}")
        css_output.append("")
    
    if size_classes:
        css_output.append("/* Size classes */")
        for cls in sorted(size_classes):
            css_output.append(f".{cls} {{ /* TODO: Add styles */ }}")
        css_output.append("")
    
    if layout_classes:
        css_output.append("/* Layout classes */")
        for cls in sorted(layout_classes):
            css_output.append(f".{cls} {{ /* TODO: Add styles */ }}")
        css_output.append("")
    
    if other_classes:
        css_output.append("/* Other classes */")
        for cls in sorted(other_classes):
            css_output.append(f".{cls} {{ /* TODO: Add styles */ }}")
    
    print("\n".join(css_output))

if __name__ == "__main__":
    missing_classes = check_missing_classes()
    generate_missing_css(missing_classes)
