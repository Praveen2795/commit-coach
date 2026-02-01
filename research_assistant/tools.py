"""Custom tools for the Research Assistant agents."""

import json
from datetime import datetime
from typing import Any


def save_research_notes(
    topic: str,
    findings: str,
    sources: list[str] | None = None
) -> dict[str, Any]:
    """
    Save research notes to memory for later use.
    
    Args:
        topic: The research topic
        findings: The research findings as text
        sources: List of source URLs or references
        
    Returns:
        Confirmation of saved notes
    """
    notes = {
        "topic": topic,
        "findings": findings,
        "sources": sources or [],
        "timestamp": datetime.now().isoformat(),
    }
    
    # In a real application, this would save to a database
    return {
        "status": "success",
        "message": f"Research notes saved for topic: {topic}",
        "notes": notes
    }


def create_outline(
    title: str,
    sections: list[str],
    target_audience: str = "general"
) -> dict[str, Any]:
    """
    Create a content outline structure.
    
    Args:
        title: Title of the content
        sections: List of section headings
        target_audience: Who the content is for
        
    Returns:
        Structured outline
    """
    outline = {
        "title": title,
        "target_audience": target_audience,
        "sections": [
            {"heading": section, "order": i + 1}
            for i, section in enumerate(sections)
        ],
        "created_at": datetime.now().isoformat(),
    }
    
    return {
        "status": "success",
        "outline": outline
    }


def analyze_text_sentiment(text: str) -> dict[str, Any]:
    """
    Analyze the sentiment and tone of text.
    
    Args:
        text: The text to analyze
        
    Returns:
        Sentiment analysis results
    """
    # Simple heuristic-based analysis (in production, use ML model)
    word_count = len(text.split())
    sentence_count = text.count('.') + text.count('!') + text.count('?')
    avg_sentence_length = word_count / max(sentence_count, 1)
    
    # Determine readability
    if avg_sentence_length < 15:
        readability = "easy"
    elif avg_sentence_length < 25:
        readability = "moderate"
    else:
        readability = "complex"
    
    return {
        "word_count": word_count,
        "sentence_count": sentence_count,
        "avg_sentence_length": round(avg_sentence_length, 1),
        "readability": readability,
        "analysis_timestamp": datetime.now().isoformat()
    }


def format_as_markdown(
    title: str,
    content: str,
    include_toc: bool = False
) -> str:
    """
    Format content as a markdown document.
    
    Args:
        title: Document title
        content: Main content
        include_toc: Whether to include table of contents
        
    Returns:
        Formatted markdown string
    """
    output = f"# {title}\n\n"
    
    if include_toc:
        output += "## Table of Contents\n\n"
        # Simple TOC extraction from headers
        lines = content.split('\n')
        for line in lines:
            if line.startswith('## '):
                section = line.replace('## ', '')
                anchor = section.lower().replace(' ', '-')
                output += f"- [{section}](#{anchor})\n"
        output += "\n---\n\n"
    
    output += content
    output += f"\n\n---\n*Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}*"
    
    return output
