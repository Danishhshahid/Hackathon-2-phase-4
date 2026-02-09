"use client";

import { useEffect, useRef, useState } from "react";
import { Send, X, Loader2, MessageSquare } from "lucide-react";
import { motion } from "framer-motion";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { ScrollArea } from "@/components/ui/scroll-area";
import { cn } from "@/lib/utils";
import { useChat } from "@/src/hooks/useChat";

export function ChatWindow({ onClose }: { onClose: () => void }) {
  const { messages, loading, sendMessage, currentConversationId } = useChat();
  const [input, setInput] = useState("");
  const scrollRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom when messages change
  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || loading) return;

    const messageToSend = input;
    setInput(""); // Clear input immediately for better UX

    await sendMessage(messageToSend);
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20, scale: 0.95 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      exit={{ opacity: 0, y: 20, scale: 0.95 }}
      transition={{ duration: 0.2 }}
      className="fixed bottom-24 right-6 w-96 h-[500px] bg-gray-900/50 backdrop-blur-xl border border-white/10 rounded-2xl shadow-2xl flex flex-col overflow-hidden z-20"
    >
      {/* Header */}
      <div className="p-4 border-b border-white/10 flex items-center justify-between bg-gradient-to-r from-blue-600/10 to-purple-600/10 backdrop-blur-md">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 shadow-lg shadow-blue-500/20">
            <MessageSquare className="w-4 h-4 text-white" />
          </div>
          <div>
            <h3 className="font-bold text-sm text-white">AI Assistant</h3>
            <p className="text-xs text-gray-400">Ask me anything about your tasks</p>
          </div>
        </div>
        <Button
          variant="ghost"
          size="icon"
          className="h-8 w-8 rounded-full hover:bg-red-500/20 hover:text-red-300 text-gray-400 transition-all"
          onClick={onClose}
        >
          <X className="w-4 h-4" />
        </Button>
      </div>

      {/* Messages */}
      <ScrollArea className="flex-1 p-4" ref={scrollRef}>
        <div className="space-y-4">
          {messages.length === 0 && (
            <div className="text-center py-8 px-4">
              <div className="mb-4 mx-auto w-16 h-16 rounded-2xl bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center shadow-lg shadow-blue-500/30">
                <MessageSquare className="w-8 h-8 text-white" />
              </div>
              <h3 className="text-lg font-bold text-white mb-2">Welcome to AI Assistant!</h3>
              <p className="text-sm text-gray-400 mb-6">I'm here to help you manage your tasks efficiently. Ask me anything!</p>

              <div className="space-y-2 max-w-xs mx-auto">
                <p className="text-xs text-gray-500 font-medium uppercase tracking-wide mb-3">Try asking:</p>
                <button
                  onClick={() => sendMessage("What tasks do I have today?")}
                  disabled={loading}
                  className="w-full text-left px-4 py-2.5 bg-white/5 hover:bg-white/10 border border-white/10 rounded-xl text-sm text-gray-300 transition-all hover:border-blue-500/30 group disabled:opacity-50"
                >
                  <span className="group-hover:text-blue-400 transition-colors">📋 What tasks do I have today?</span>
                </button>
                <button
                  onClick={() => sendMessage("Help me create a new task")}
                  disabled={loading}
                  className="w-full text-left px-4 py-2.5 bg-white/5 hover:bg-white/10 border border-white/10 rounded-xl text-sm text-gray-300 transition-all hover:border-blue-500/30 group disabled:opacity-50"
                >
                  <span className="group-hover:text-blue-400 transition-colors">✨ Help me create a new task</span>
                </button>
                <button
                  onClick={() => sendMessage("Show my task progress")}
                  disabled={loading}
                  className="w-full text-left px-4 py-2.5 bg-white/5 hover:bg-white/10 border border-white/10 rounded-xl text-sm text-gray-300 transition-all hover:border-blue-500/30 group disabled:opacity-50"
                >
                  <span className="group-hover:text-blue-400 transition-colors">📊 Show my task progress</span>
                </button>
              </div>
            </div>
          )}
          {messages.map((msg) => (
            <div
              key={msg.id}
              className={cn(
                "flex w-full animate-fade-in",
                msg.role === "user" ? "justify-end" : "justify-start"
              )}
            >
              <div
                className={cn(
                  "max-w-[85%] rounded-2xl px-4 py-2.5 text-sm shadow-md backdrop-blur-sm transition-all leading-relaxed",
                  msg.role === "user"
                    ? "bg-gradient-to-br from-blue-600 to-purple-600 text-white rounded-br-sm border border-blue-400/30"
                    : "bg-white/10 text-gray-100 rounded-bl-sm border border-white/5"
                )}
              >
                {msg.content}
              </div>
            </div>
          ))}
          {loading && (
            <div className="flex justify-start">
              <div className="bg-white/10 border border-white/5 rounded-2xl rounded-bl-sm px-4 py-2.5 flex items-center gap-2">
                <Loader2 className="w-4 h-4 animate-spin text-blue-400" />
                <span className="text-xs text-gray-300 font-medium">Thinking...</span>
              </div>
            </div>
          )}
        </div>
      </ScrollArea>

      {/* Input */}
      <div className="p-4 border-t border-white/10 bg-white/5 backdrop-blur-md">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleSend();
          }}
          className="flex items-center gap-2"
        >
          <Input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Type a message..."
            className="flex-1 bg-gray-800/50 text-white placeholder:text-gray-400 border-white/10 focus-visible:ring-blue-500/50 focus-visible:border-blue-500/50 focus-visible:ring-offset-0 focus-visible:ring-2 rounded-xl transition-all"
            disabled={loading}
          />
          <Button
            type="submit"
            size="icon"
            disabled={loading || !input.trim()}
            className="rounded-full shrink-0 bg-gradient-to-r from-blue-500 to-purple-600 hover:shadow-lg hover:shadow-blue-500/25 disabled:opacity-50 disabled:bg-gray-700 transition-all active:scale-95"
          >
            <Send className="w-4 h-4" />
          </Button>
        </form>
      </div>
    </motion.div>
  );
}
