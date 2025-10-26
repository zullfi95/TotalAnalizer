import React, { useState, useEffect, useRef } from 'react';
import './TeamAutocomplete.css';

interface Team {
  id: number;
  name: string;
  league: string;
  country: string;
}

interface TeamAutocompleteProps {
  placeholder: string;
  value: string;
  onChange: (value: string) => void;
  onSelect: (team: Team) => void;
  teams: Team[];
}

const TeamAutocomplete: React.FC<TeamAutocompleteProps> = ({
  placeholder,
  value,
  onChange,
  onSelect,
  teams
}) => {
  const [isOpen, setIsOpen] = useState(false);
  const [filteredTeams, setFilteredTeams] = useState<Team[]>([]);
  const [selectedIndex, setSelectedIndex] = useState(-1);
  const inputRef = useRef<HTMLInputElement>(null);
  const dropdownRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (value.length > 0) {
      const filtered = teams.filter(team =>
        team.name.toLowerCase().includes(value.toLowerCase()) ||
        team.league.toLowerCase().includes(value.toLowerCase()) ||
        team.country.toLowerCase().includes(value.toLowerCase())
      );
      setFilteredTeams(filtered.slice(0, 10)); // Показываем только первые 10
      setIsOpen(filtered.length > 0);
    } else {
      setFilteredTeams([]);
      setIsOpen(false);
    }
    setSelectedIndex(-1);
  }, [value, teams]);

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (
        dropdownRef.current &&
        !dropdownRef.current.contains(event.target as Node) &&
        inputRef.current &&
        !inputRef.current.contains(event.target as Node)
      ) {
        setIsOpen(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (!isOpen) return;

    switch (e.key) {
      case 'ArrowDown':
        e.preventDefault();
        setSelectedIndex(prev => 
          prev < filteredTeams.length - 1 ? prev + 1 : prev
        );
        break;
      case 'ArrowUp':
        e.preventDefault();
        setSelectedIndex(prev => prev > 0 ? prev - 1 : -1);
        break;
      case 'Enter':
        e.preventDefault();
        if (selectedIndex >= 0 && selectedIndex < filteredTeams.length) {
          handleTeamSelect(filteredTeams[selectedIndex]);
        }
        break;
      case 'Escape':
        setIsOpen(false);
        setSelectedIndex(-1);
        break;
    }
  };

  const handleTeamSelect = (team: Team) => {
    onChange(team.name);
    onSelect(team);
    setIsOpen(false);
    setSelectedIndex(-1);
  };

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    onChange(e.target.value);
  };

  return (
    <div className="team-autocomplete">
      <input
        ref={inputRef}
        type="text"
        placeholder={placeholder}
        value={value}
        onChange={handleInputChange}
        onKeyDown={handleKeyDown}
        onFocus={() => value.length > 0 && setIsOpen(true)}
        className="team-input"
        autoComplete="off"
      />
      
      {isOpen && filteredTeams.length > 0 && (
        <div ref={dropdownRef} className="team-dropdown">
          {filteredTeams.map((team, index) => (
            <div
              key={team.id}
              className={`team-option ${index === selectedIndex ? 'selected' : ''}`}
              onClick={() => handleTeamSelect(team)}
              onMouseEnter={() => setSelectedIndex(index)}
            >
              <div className="team-name">{team.name}</div>
              <div className="team-details">
                <span className="team-league">{team.league}</span>
                <span className="team-country">{team.country}</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default TeamAutocomplete;
