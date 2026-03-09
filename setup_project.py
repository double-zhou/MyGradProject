import os

def create_structure():
    # 定义需要创建的目录
    dirs = [
        'edusmart',
        'core',
        'core/migrations',
        'templates',
        'static',
        'static/css',
        'static/js',
        'static/img',
        'media',
        'media/avatars',
        'media/courses',
        'media/videos',
    ]

    # 定义需要创建的空文件 (主要是 __init__.py)
    files = [
        'edusmart/__init__.py',
        'core/__init__.py',
        'core/migrations/__init__.py',
    ]

    print("正在初始化项目目录结构...")

    # 创建目录
    for d in dirs:
        if not os.path.exists(d):
            os.makedirs(d)
            print(f"  [+] 创建目录: {d}")
        else:
            print(f"  [.] 目录已存在: {d}")

    # 创建空文件
    for f in files:
        if not os.path.exists(f):
            with open(f, 'w') as fp:
                pass
            print(f"  [+] 创建文件: {f}")
        else:
            print(f"  [.] 文件已存在: {f}")

    print("\n✅ 目录结构初始化完成！")
    print("请继续将之前的代码文件复制到对应的文件夹中。")

if __name__ == '__main__':
    create_structure()