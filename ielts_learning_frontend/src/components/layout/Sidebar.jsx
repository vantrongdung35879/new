import { useState } from 'react';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Separator } from '@/components/ui/separator';
import {
  Home,
  BookOpen,
  Brain,
  PenTool,
  Mic,
  Headphones,
  BarChart3,
  Settings,
  HelpCircle,
  Play,
  RotateCcw,
  Plus,
  Target,
  ChevronDown,
  ChevronRight,
} from 'lucide-react';
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from '@/components/ui/collapsible';
import useLearningStore from '../../stores/learningStore';

const Sidebar = ({ isOpen, onClose }) => {
  const [expandedSections, setExpandedSections] = useState({
    learning: true,
    practice: false,
    assessment: false,
  });

  const { filters, setFilters } = useLearningStore();

  const toggleSection = (section) => {
    setExpandedSections(prev => ({
      ...prev,
      [section]: !prev[section]
    }));
  };

  const menuItems = [
    {
      id: 'dashboard',
      label: 'Trang chủ',
      icon: Home,
      path: '/',
      badge: null,
    },
    {
      id: 'learning',
      label: 'Học tập',
      icon: BookOpen,
      isSection: true,
      children: [
        {
          id: 'quick-practice',
          label: 'Luyện tập nhanh',
          icon: Play,
          path: '/practice',
          badge: null,
        },
        {
          id: 'review',
          label: 'Ôn tập',
          icon: RotateCcw,
          path: '/review',
          badge: '12', // Number of items due for review
        },
        {
          id: 'new-lesson',
          label: 'Bài học mới',
          icon: Plus,
          path: '/lessons/new',
          badge: null,
        },
        {
          id: 'weak-areas',
          label: 'Điểm yếu',
          icon: Target,
          path: '/practice/weak',
          badge: '5',
        },
      ],
    },
    {
      id: 'practice',
      label: 'Luyện tập chuyên sâu',
      icon: Brain,
      isSection: true,
      children: [
        {
          id: 'grammar',
          label: 'Ngữ pháp',
          icon: BookOpen,
          path: '/practice/grammar',
          badge: null,
        },
        {
          id: 'vocabulary',
          label: 'Từ vựng',
          icon: BookOpen,
          path: '/practice/vocabulary',
          badge: null,
        },
        {
          id: 'reading',
          label: 'Đọc hiểu',
          icon: BookOpen,
          path: '/practice/reading',
          badge: null,
        },
        {
          id: 'listening',
          label: 'Nghe hiểu',
          icon: Headphones,
          path: '/practice/listening',
          badge: null,
        },
      ],
    },
    {
      id: 'assessment',
      label: 'Đánh giá',
      icon: PenTool,
      isSection: true,
      children: [
        {
          id: 'writing',
          label: 'Viết',
          icon: PenTool,
          path: '/assessment/writing',
          badge: null,
        },
        {
          id: 'speaking',
          label: 'Nói',
          icon: Mic,
          path: '/assessment/speaking',
          badge: null,
        },
      ],
    },
    {
      id: 'progress',
      label: 'Tiến độ',
      icon: BarChart3,
      path: '/progress',
      badge: null,
    },
    {
      id: 'settings',
      label: 'Cài đặt',
      icon: Settings,
      path: '/settings',
      badge: null,
    },
    {
      id: 'help',
      label: 'Trợ giúp',
      icon: HelpCircle,
      path: '/help',
      badge: null,
    },
  ];

  const handleItemClick = (item) => {
    if (item.isSection) {
      toggleSection(item.id);
    } else {
      // Handle navigation
      console.log('Navigate to:', item.path);
      
      // Update filters based on selected practice type
      if (item.id === 'grammar') {
        setFilters({ skill_type: 'grammar' });
      } else if (item.id === 'vocabulary') {
        setFilters({ skill_type: 'vocabulary' });
      } else if (item.id === 'reading') {
        setFilters({ skill_type: 'reading' });
      } else if (item.id === 'listening') {
        setFilters({ skill_type: 'listening' });
      } else if (item.id === 'review') {
        setFilters({ session_type: 'review' });
      } else if (item.id === 'weak-areas') {
        setFilters({ session_type: 'weak' });
      } else {
        setFilters({ session_type: 'practice' });
      }
      
      // Close mobile sidebar
      if (window.innerWidth < 768) {
        onClose();
      }
    }
  };

  const renderMenuItem = (item, level = 0) => {
    const Icon = item.icon;
    const isExpanded = expandedSections[item.id];
    
    if (item.isSection) {
      return (
        <Collapsible
          key={item.id}
          open={isExpanded}
          onOpenChange={() => toggleSection(item.id)}
        >
          <CollapsibleTrigger asChild>
            <Button
              variant="ghost"
              className="w-full justify-start gap-2 px-3 py-2 h-auto"
              onClick={() => handleItemClick(item)}
            >
              <Icon className="h-4 w-4" />
              <span className="flex-1 text-left">{item.label}</span>
              {isExpanded ? (
                <ChevronDown className="h-4 w-4" />
              ) : (
                <ChevronRight className="h-4 w-4" />
              )}
            </Button>
          </CollapsibleTrigger>
          <CollapsibleContent className="space-y-1">
            {item.children?.map(child => renderMenuItem(child, level + 1))}
          </CollapsibleContent>
        </Collapsible>
      );
    }

    return (
      <Button
        key={item.id}
        variant="ghost"
        className={`w-full justify-start gap-2 px-3 py-2 h-auto ${
          level > 0 ? 'ml-4' : ''
        }`}
        onClick={() => handleItemClick(item)}
      >
        <Icon className="h-4 w-4" />
        <span className="flex-1 text-left">{item.label}</span>
        {item.badge && (
          <Badge variant="secondary" className="text-xs">
            {item.badge}
          </Badge>
        )}
      </Button>
    );
  };

  return (
    <>
      {/* Mobile overlay */}
      {isOpen && (
        <div
          className="fixed inset-0 z-40 bg-black/50 md:hidden"
          onClick={onClose}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`
          fixed left-0 top-16 z-50 h-[calc(100vh-4rem)] w-64 transform border-r bg-background transition-transform duration-200 ease-in-out
          md:relative md:top-0 md:h-[calc(100vh-4rem)] md:translate-x-0
          ${isOpen ? 'translate-x-0' : '-translate-x-full'}
        `}
      >
        <ScrollArea className="h-full px-3 py-4">
          <div className="space-y-1">
            {menuItems.map(item => renderMenuItem(item))}
          </div>
          
          <Separator className="my-4" />
          
          {/* Quick stats */}
          <div className="space-y-3">
            <h4 className="text-sm font-medium text-muted-foreground px-3">
              Thống kê nhanh
            </h4>
            <div className="space-y-2 px-3">
              <div className="flex justify-between text-sm">
                <span>Hôm nay</span>
                <span className="font-medium">8/10 câu</span>
              </div>
              <div className="flex justify-between text-sm">
                <span>Tuần này</span>
                <span className="font-medium">45/70 câu</span>
              </div>
              <div className="flex justify-between text-sm">
                <span>Độ chính xác</span>
                <span className="font-medium text-green-600">85%</span>
              </div>
            </div>
          </div>
          
          <Separator className="my-4" />
          
          {/* Level progress */}
          <div className="space-y-3">
            <h4 className="text-sm font-medium text-muted-foreground px-3">
              Tiến độ cấp độ
            </h4>
            <div className="px-3">
              <div className="flex justify-between text-sm mb-2">
                <span>A1 → A2</span>
                <span className="font-medium">75%</span>
              </div>
              <div className="w-full bg-secondary rounded-full h-2">
                <div 
                  className="bg-primary h-2 rounded-full transition-all duration-300" 
                  style={{ width: '75%' }}
                />
              </div>
            </div>
          </div>
        </ScrollArea>
      </aside>
    </>
  );
};

export default Sidebar;

