import React, { useState, useRef, KeyboardEvent } from 'react';
import '../styles/TagInput.css';

interface TagInputProps {
  value: string[];
  onChange: (tags: string[]) => void;
  placeholder?: string;
  maxTags?: number;
  className?: string;
  id?: string;
  'aria-label'?: string;
}

const TagInput: React.FC<TagInputProps> = ({
  value,
  onChange,
  placeholder = "Enter tags...",
  maxTags = 10,
  className = "",
  id,
  'aria-label': ariaLabel
}) => {
  const [inputValue, setInputValue] = useState('');
  const [isFocused, setIsFocused] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  const addTag = (tag: string) => {
    const trimmedTag = tag.trim();
    if (trimmedTag && !value.includes(trimmedTag) && value.length < maxTags) {
      onChange([...value, trimmedTag]);
      setInputValue('');
    }
  };

  const removeTag = (indexToRemove: number) => {
    onChange(value.filter((_, index) => index !== indexToRemove));
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter' || e.key === ',') {
      e.preventDefault();
      if (inputValue.trim()) {
        addTag(inputValue);
      }
    } else if (e.key === 'Backspace' && !inputValue && value.length > 0) {
      removeTag(value.length - 1);
    }
  };

  const handleBlur = () => {
    setIsFocused(false);
    if (inputValue.trim()) {
      addTag(inputValue);
    }
  };

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const newValue = e.target.value;
    // Remove commas from input as they're used as separators
    const cleanValue = newValue.replace(/,/g, '');
    setInputValue(cleanValue);
  };

  const handlePaste = (e: React.ClipboardEvent<HTMLInputElement>) => {
    e.preventDefault();
    const pastedText = e.clipboardData.getData('text');
    const tags = pastedText.split(/[,\n]/).map(tag => tag.trim()).filter(tag => tag.length > 0);
    
    // Add all valid tags that don't exceed the limit
    const remainingSlots = maxTags - value.length;
    const tagsToAdd = tags.slice(0, remainingSlots);
    
    const newTags = [...value];
    tagsToAdd.forEach(tag => {
      if (!newTags.includes(tag)) {
        newTags.push(tag);
      }
    });
    
    if (newTags.length !== value.length) {
      onChange(newTags);
    }
  };

  const handleContainerClick = () => {
    inputRef.current?.focus();
  };

  const handleTagKeyDown = (e: KeyboardEvent<HTMLButtonElement>, index: number) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      removeTag(index);
    }
  };

  return (
    <div 
      ref={containerRef}
      className={`tag-input-container ${className} ${isFocused ? 'focused' : ''}`}
      onClick={handleContainerClick}
      role="combobox"
      aria-expanded={isFocused}
      aria-haspopup="listbox"
      aria-label={ariaLabel}
    >
      <div className="tags-wrapper" role="listbox">
        {value.map((tag, index) => (
          <span key={index} className="tag" role="option" aria-selected="true">
            <span className="tag-text">{tag}</span>
            <button
              type="button"
              className="tag-remove"
              onClick={(e) => {
                e.stopPropagation();
                removeTag(index);
              }}
              onKeyDown={(e) => handleTagKeyDown(e, index)}
              aria-label={`Remove ${tag}`}
              title={`Remove ${tag}`}
            >
              ×
            </button>
          </span>
        ))}
        <input
          ref={inputRef}
          id={id}
          type="text"
          value={inputValue}
          onChange={handleInputChange}
          onKeyDown={handleKeyDown}
          onFocus={() => setIsFocused(true)}
          onBlur={handleBlur}
          onPaste={handlePaste}
          placeholder={value.length === 0 ? placeholder : `Add more tags (${value.length}/${maxTags})`}
          className="tag-input-field"
          disabled={value.length >= maxTags}
          aria-label={ariaLabel ? `${ariaLabel} input` : 'Add tag'}
          aria-describedby={value.length >= maxTags ? 'tag-limit-message' : undefined}
        />
      </div>
      {value.length > 0 && (
        <small className="tag-count">
          {value.length} tag{value.length !== 1 ? 's' : ''} added
        </small>
      )}
      {value.length >= maxTags && (
        <small id="tag-limit-message" className="tag-limit-message">
          Maximum {maxTags} tags reached
        </small>
      )}
    </div>
  );
};

export default TagInput;
