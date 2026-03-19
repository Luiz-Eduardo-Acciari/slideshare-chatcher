from setuptools import setup, find_packages

with open("README.md", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="slideshare-dl",
    version="1.0.0",
    description="Download SlideShare presentations as PDF (2025-compatible)",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="slideshare-dl contributors",
    url="https://github.com/your-username/slideshare-dl",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "requests>=2.28",
        "beautifulsoup4>=4.11",
        "Pillow>=9.0",
    ],
    entry_points={
        "console_scripts": [
            "slideshare-dl=slideshare_dl.__main__:main",
        ]
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
)
