import React from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import remarkBreaks from 'remark-breaks';
import { Message as MessageType } from '@/types';
import { formatTime } from '@/utils/helpers';
import { cn } from '@/utils/helpers';

interface ChatMessageProps {
  message: MessageType;
}

export const ChatMessage: React.FC<ChatMessageProps> = ({ message }) => {
  const isUser = message.role === 'user';
  const isSystem = message.role === 'system';
  const getTextFromChildren = (children: React.ReactNode[]) =>
    children
      .map((child) => {
        if (typeof child === 'string') return child;
        if (React.isValidElement(child) && typeof child.props?.children === 'string') {
          return child.props.children;
        }
        return '';
      })
      .join(' ')
      .trim();

  if (isSystem) {
    return (
      <div className="flex justify-center my-4">
        <div className="bg-blue-50 text-blue-800 px-4 py-2 rounded-lg text-sm max-w-md text-center">
          {message.content}
        </div>
      </div>
    );
  }

  return (
    <div className={cn('flex mb-4', isUser ? 'justify-end' : 'justify-start')}>
      <div className="flex flex-col gap-1">
        <div className="flex items-start gap-2">
          {!isUser && <div className="text-2xl mt-1">🤖</div>}
          <div className={cn('max-w-[85%] md:max-w-2xl', isUser ? 'ml-12' : '')}>
            <div
              className={cn(
                'px-4 py-3   rounded-2xl shadow-sm',
                isUser
                  ? 'bg-primary-600 text-white rounded-br-none'
                  : 'bg-white text-gray-800 rounded-bl-none border border-gray-200'
              )}
            >
              {isUser ? (
                <p className="text-sm whitespace-pre-wrap">{message.content}</p>
              ) : (
                <div
                  style={{ all: 'unset' }}
                  className="text-sm max-w-none whitespace-pre-wrap leading-relaxed"
                >
                  <ReactMarkdown 
                  
                    remarkPlugins={[remarkGfm, remarkBreaks]}
                    components={{
                      a: ({node, ...props}) => <a {...props} className="text-primary-600 hover:underline" target="_blank" rel="noopener noreferrer" />,
                      strong: ({node, ...props}) => <strong {...props} className="font-semibold text-gray-900" />,
                      ul: ({node, ...props}) => <ul {...props} className="list-none ml-0 my-2" />,
                      li: ({node, ...props}) => {
                        const text = getTextFromChildren(
                          React.Children.toArray(props.children)
                        );
                        const isOption = /^.*\bOption\s*\d+/i.test(text);
                        return (
                          <li
                            {...props}
                            className={cn(
                              'pl-0',
                              isOption
                                ? 'mt-2 first:mt-0 mb-3 last:mb-0'
                                : 'mt-1'
                            )}
                          />
                        );
                      },
                      p: ({node, ...props}) => {
                        const children = React.Children.toArray(props.children);
                        const lines: React.ReactNode[][] = [];
                        let current: React.ReactNode[] = [];
                        children.forEach((child) => {
                          if (React.isValidElement(child) && child.type === 'br') {
                            lines.push(current);
                            current = [];
                          } else {
                            current.push(child);
                          }
                        });
                        if (current.length > 0) lines.push(current);

                        return (
                          <div className="my-2">
                            {lines.map((line, index) => {
                              const text = getTextFromChildren(line);
                              const isTrip = /^Trip\s*\d+\s*:/i.test(text);
                              return (
                                <div key={index}>
                                  {isTrip && index !== 0 && (
                                    <div className="h-4" />
                                  )}
                                  <div className={cn('leading-relaxed', isTrip ? 'font-medium' : '')}>
                                    {line.length > 0 ? <span>{line}</span> : null}
                                  </div>
                                </div>
                              );
                            })}
                          </div>
                        );
                      },
                      br: () => <span />,
                      table: ({ node, className, ...props }) => (
                        <div className="overflow-x-auto my-2">
                          <table
                            {...props}
                            className={cn(
                              'min-w-max w-full border-collapse text-sm',
                              className
                            )}
                          />
                        </div>
                      ),
                      thead: ({ node, className, ...props }) => (
                        <thead {...props} className={cn('bg-gray-50', className)} />
                      ),
                      th: ({ node, className, ...props }) => (
                        <th
                          {...props}
                          className={cn(
                            'px-3 py-2 text-left font-semibold text-gray-700 border border-gray-200 whitespace-nowrap',
                            className
                          )}
                        />
                      ),
                      td: ({ node, className, ...props }) => (
                        <td
                          {...props}
                          className={cn(
                            'px-3 py-2 text-gray-700 border border-gray-200 whitespace-nowrap',
                            className
                          )}
                        />
                      ),
                    }}
                  >
                    {message.content}
                  </ReactMarkdown>
                
                </div>
              )}
            </div>
          </div>
          {isUser && <div className="text-2xl mt-1">👤</div>}
        </div>
        <div
          className={cn(
            'text-xs',
            isUser ? 'text-right mr-10' : 'text-left ml-10'
          )}
        >
          <span className="text-gray-500">{formatTime(message.timestamp)}</span>
        </div>
      </div>
    </div>
  );
};
