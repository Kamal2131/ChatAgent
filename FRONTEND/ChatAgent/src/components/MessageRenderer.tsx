import React from 'react';

interface MessageRendererProps {
  content: string;
}

export function MessageRenderer({ content }: MessageRendererProps) {
  // Function to render formatted text with markdown-like syntax
  const renderFormattedText = (text: string) => {
    // Split by lines to handle different formatting
    const lines = text.split('\n');
    
    return lines.map((line, index) => {
      // Handle headers (lines starting with #)
      if (line.startsWith('# ')) {
        return (
          <h1 key={index} className="text-lg font-bold text-white mb-2">
            {line.substring(2)}
          </h1>
        );
      }
      
      if (line.startsWith('## ')) {
        return (
          <h2 key={index} className="text-base font-semibold text-white mb-2">
            {line.substring(3)}
          </h2>
        );
      }
      
      // Handle bullet points
      if (line.startsWith('- ') || line.startsWith('• ')) {
        return (
          <div key={index} className="flex items-start gap-2 mb-1">
            <span className="text-blue-400 mt-1">•</span>
            <span className="text-slate-200">{line.substring(2)}</span>
          </div>
        );
      }
      
      // Handle numbered lists
      if (/^\d+\.\s/.test(line)) {
        const match = line.match(/^(\d+)\.\s(.*)$/);
        if (match) {
          return (
            <div key={index} className="flex items-start gap-2 mb-1">
              <span className="text-blue-400 font-medium">{match[1]}.</span>
              <span className="text-slate-200">{match[2]}</span>
            </div>
          );
        }
      }
      
      // Handle code blocks (lines with backticks)
      if (line.includes('`')) {
        const parts = line.split('`');
        return (
          <div key={index} className="mb-1">
            {parts.map((part, partIndex) => 
              partIndex % 2 === 1 ? (
                <code key={partIndex} className="bg-slate-800 text-blue-300 px-1 py-0.5 rounded text-xs font-mono">
                  {part}
                </code>
              ) : (
                <span key={partIndex} className="text-slate-200">{part}</span>
              )
            )}
          </div>
        );
      }
      
      // Handle bold text (**text**)
      if (line.includes('**')) {
        const parts = line.split('**');
        return (
          <div key={index} className="mb-1">
            {parts.map((part, partIndex) => 
              partIndex % 2 === 1 ? (
                <strong key={partIndex} className="font-semibold text-white">{part}</strong>
              ) : (
                <span key={partIndex} className="text-slate-200">{part}</span>
              )
            )}
          </div>
        );
      }
      
      // Handle empty lines
      if (line.trim() === '') {
        return <div key={index} className="h-2" />;
      }
      
      // Regular text
      return (
        <div key={index} className="text-slate-200 mb-1">
          {line}
        </div>
      );
    });
  };

  return (
    <div className="space-y-1">
      {renderFormattedText(content)}
    </div>
  );
}