/** Message component for displaying individual chat messages */
import React from 'react';
import { Message as MessageModel } from '../../models/message';
import { format } from 'date-fns';

interface MessageProps {
  message: MessageModel;
  isOwn: boolean;
}

export const Message: React.FC<MessageProps> = ({ message, isOwn }) => {
  const messageContainerClasses = isOwn
    ? 'flex justify-end'
    : 'flex justify-start';

  const messageBubbleClasses = isOwn
    ? 'bg-gradient-to-br from-blue-600 to-purple-600 text-white rounded-2xl rounded-tr-sm border border-blue-400/30'
    : 'bg-white/10 text-gray-100 rounded-2xl rounded-tl-sm border border-white/5';

  return (
    <div className={`mb-2 animate-fade-in-up ${messageContainerClasses}`}>
      <div className={`max-w-[85%] md:max-w-md lg:max-w-lg xl:max-w-xl px-5 py-3 shadow-md backdrop-blur-sm ${messageBubbleClasses}`}>
        <div className="text-sm leading-relaxed tracking-wide font-light">{message.content}</div>
        <div className={`text-[10px] mt-2 font-medium opacity-70 flex justify-end`}>
          {format(message.timestamp, 'HH:mm')}
        </div>
      </div>
    </div>
  );
};

export default Message;