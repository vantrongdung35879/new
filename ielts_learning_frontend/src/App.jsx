import { useState, useEffect } from 'react';
import { Toaster } from 'react-hot-toast';
import Header from './components/layout/Header';
import Sidebar from './components/layout/Sidebar';
import LoginForm from './components/auth/LoginForm';
import RegisterForm from './components/auth/RegisterForm';
import QuestionCard from './components/learning/QuestionCard';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { 
  Play, 
  RotateCcw, 
  Plus, 
  Target, 
  BookOpen, 
  Brain,
  TrendingUp,
  Calendar,
  Clock,
  Trophy
} from 'lucide-react';
import useAuthStore from './stores/authStore';
import useLearningStore from './stores/learningStore';
import './App.css';

function App() {
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
  const [authMode, setAuthMode] = useState('login'); // 'login' or 'register'
  const [currentView, setCurrentView] = useState('dashboard'); // 'dashboard', 'practice', 'auth'
  
  const { user, isAuthenticated, isLoading, initialize } = useAuthStore();
  const { 
    currentSession, 
    currentQuestion, 
    startSession, 
    resetSession,
    filters,
    setFilters 
  } = useLearningStore();

  // Initialize auth on app start
  useEffect(() => {
    initialize();
  }, [initialize]);

  // Handle mobile menu toggle
  const handleMenuToggle = () => {
    setIsMobileMenuOpen(!isMobileMenuOpen);
  };

  // Handle starting a practice session
  const handleStartPractice = async (sessionType = 'practice', questionCount = 10) => {
    const result = await startSession(sessionType, questionCount);
    if (result.success) {
      setCurrentView('practice');
    }
  };

  // Handle ending practice session
  const handleEndPractice = () => {
    resetSession();
    setCurrentView('dashboard');
  };

  // Show loading screen
  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto mb-4"></div>
          <p className="text-muted-foreground">Đang tải...</p>
        </div>
      </div>
    );
  }

  // Show auth forms if not authenticated
  if (!isAuthenticated) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center p-4">
        <div className="w-full max-w-md">
          {authMode === 'login' ? (
            <LoginForm onSwitchToRegister={() => setAuthMode('register')} />
          ) : (
            <RegisterForm onSwitchToLogin={() => setAuthMode('login')} />
          )}
        </div>
        <Toaster position="top-right" />
      </div>
    );
  }

  // Dashboard view
  const DashboardView = () => (
    <div className="space-y-6">
      {/* Welcome section */}
      <div className="bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-lg p-6">
        <h1 className="text-2xl font-bold mb-2">
          Chào mừng trở lại, {user?.full_name || user?.username}!
        </h1>
        <p className="text-blue-100 mb-4">
          Hãy tiếp tục hành trình học tiếng Anh của bạn
        </p>
        <div className="flex flex-wrap gap-4">
          <div className="flex items-center gap-2">
            <Trophy className="h-5 w-5" />
            <span>Cấp độ: {user?.current_level || 'A0'}</span>
          </div>
          <div className="flex items-center gap-2">
            <TrendingUp className="h-5 w-5" />
            <span>Mục tiêu: {user?.target_level || 'B2'}</span>
          </div>
          <div className="flex items-center gap-2">
            <Calendar className="h-5 w-5" />
            <span>Streak: {user?.streak_count || 0} ngày</span>
          </div>
        </div>
      </div>

      {/* Quick actions */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card className="cursor-pointer hover:shadow-md transition-shadow" onClick={() => handleStartPractice('practice', 10)}>
          <CardHeader className="pb-3">
            <div className="flex items-center gap-2">
              <Play className="h-5 w-5 text-green-600" />
              <CardTitle className="text-lg">Luyện tập nhanh</CardTitle>
            </div>
          </CardHeader>
          <CardContent>
            <CardDescription>
              Bắt đầu phiên luyện tập 10 câu hỏi ngẫu nhiên
            </CardDescription>
          </CardContent>
        </Card>

        <Card className="cursor-pointer hover:shadow-md transition-shadow" onClick={() => handleStartPractice('review', 15)}>
          <CardHeader className="pb-3">
            <div className="flex items-center gap-2">
              <RotateCcw className="h-5 w-5 text-blue-600" />
              <CardTitle className="text-lg">Ôn tập</CardTitle>
            </div>
          </CardHeader>
          <CardContent>
            <CardDescription>
              Ôn lại những câu hỏi đã học
            </CardDescription>
            <Badge variant="secondary" className="mt-2">12 câu</Badge>
          </CardContent>
        </Card>

        <Card className="cursor-pointer hover:shadow-md transition-shadow" onClick={() => handleStartPractice('new', 8)}>
          <CardHeader className="pb-3">
            <div className="flex items-center gap-2">
              <Plus className="h-5 w-5 text-purple-600" />
              <CardTitle className="text-lg">Bài học mới</CardTitle>
            </div>
          </CardHeader>
          <CardContent>
            <CardDescription>
              Khám phá những câu hỏi chưa từng làm
            </CardDescription>
          </CardContent>
        </Card>

        <Card className="cursor-pointer hover:shadow-md transition-shadow" onClick={() => handleStartPractice('weak', 12)}>
          <CardHeader className="pb-3">
            <div className="flex items-center gap-2">
              <Target className="h-5 w-5 text-orange-600" />
              <CardTitle className="text-lg">Điểm yếu</CardTitle>
            </div>
          </CardHeader>
          <CardContent>
            <CardDescription>
              Cải thiện những kỹ năng còn yếu
            </CardDescription>
            <Badge variant="secondary" className="mt-2">5 chủ đề</Badge>
          </CardContent>
        </Card>
      </div>

      {/* Progress overview */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Daily progress */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Clock className="h-5 w-5" />
              Tiến độ hôm nay
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <div className="flex justify-between text-sm mb-2">
                <span>Mục tiêu hàng ngày</span>
                <span>8/10 câu</span>
              </div>
              <Progress value={80} className="h-2" />
            </div>
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div>
                <p className="text-muted-foreground">Đã hoàn thành</p>
                <p className="text-2xl font-bold text-green-600">8</p>
              </div>
              <div>
                <p className="text-muted-foreground">Độ chính xác</p>
                <p className="text-2xl font-bold text-blue-600">85%</p>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Level progress */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <TrendingUp className="h-5 w-5" />
              Tiến độ cấp độ
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <div className="flex justify-between text-sm mb-2">
                <span>A1 → A2</span>
                <span>75%</span>
              </div>
              <Progress value={75} className="h-2" />
            </div>
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div>
                <p className="text-muted-foreground">Điểm hiện tại</p>
                <p className="text-2xl font-bold text-purple-600">{user?.total_points || 0}</p>
              </div>
              <div>
                <p className="text-muted-foreground">Cần thêm</p>
                <p className="text-2xl font-bold text-orange-600">250</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Recent activity */}
      <Card>
        <CardHeader>
          <CardTitle>Hoạt động gần đây</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            <div className="flex items-center gap-3 p-3 bg-green-50 rounded-lg">
              <div className="w-2 h-2 bg-green-500 rounded-full"></div>
              <div className="flex-1">
                <p className="text-sm font-medium">Hoàn thành bài luyện tập Ngữ pháp</p>
                <p className="text-xs text-muted-foreground">2 giờ trước • 8/10 câu đúng</p>
              </div>
              <Badge variant="secondary">+80 điểm</Badge>
            </div>
            <div className="flex items-center gap-3 p-3 bg-blue-50 rounded-lg">
              <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
              <div className="flex-1">
                <p className="text-sm font-medium">Ôn tập từ vựng chủ đề Family</p>
                <p className="text-xs text-muted-foreground">1 ngày trước • 12/15 câu đúng</p>
              </div>
              <Badge variant="secondary">+120 điểm</Badge>
            </div>
            <div className="flex items-center gap-3 p-3 bg-purple-50 rounded-lg">
              <div className="w-2 h-2 bg-purple-500 rounded-full"></div>
              <div className="flex-1">
                <p className="text-sm font-medium">Đạt streak 7 ngày liên tiếp</p>
                <p className="text-xs text-muted-foreground">2 ngày trước</p>
              </div>
              <Badge variant="secondary">+50 điểm</Badge>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );

  // Practice view
  const PracticeView = () => (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Phiên luyện tập</h1>
        <Button variant="outline" onClick={handleEndPractice}>
          Kết thúc
        </Button>
      </div>
      
      {currentQuestion ? (
        <QuestionCard />
      ) : (
        <Card className="w-full max-w-2xl mx-auto">
          <CardContent className="flex flex-col items-center justify-center h-64 space-y-4">
            <Brain className="h-12 w-12 text-muted-foreground" />
            <p className="text-muted-foreground text-center">
              Đang chuẩn bị câu hỏi cho bạn...
            </p>
          </CardContent>
        </Card>
      )}
    </div>
  );

  return (
    <div className="min-h-screen bg-background">
      <Header 
        onMenuToggle={handleMenuToggle} 
        isMobileMenuOpen={isMobileMenuOpen} 
      />
      
      <div className="flex">
        <Sidebar 
          isOpen={isMobileMenuOpen} 
          onClose={() => setIsMobileMenuOpen(false)} 
        />
        
        <main className="flex-1 p-6 md:ml-0">
          <div className="max-w-7xl mx-auto">
            {currentView === 'dashboard' && <DashboardView />}
            {currentView === 'practice' && <PracticeView />}
          </div>
        </main>
      </div>
      
      <Toaster position="top-right" />
    </div>
  );
}

export default App;
