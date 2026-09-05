// client/src/App.test.jsx
import { render, screen, fireEvent, waitFor, act } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import axios from 'axios';
import App from './App';

jest.mock('axios');

const mockTodos = [
  { id: 1, title: 'Learn React', completed: false, created_at: '2026-04-06T00:00:00.000Z', updated_at: '2026-04-06T00:00:00.000Z' },
  { id: 2, title: 'Build API', completed: true, created_at: '2026-04-06T00:00:00.000Z', updated_at: '2026-04-06T00:00:00.000Z' }
];

describe('App', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  test('renders the app title', async () => {
    axios.get.mockResolvedValue({ data: [] });
    await act(async () => {
      render(<App />);
    });
    expect(screen.getByText('React + Express + Sequelize Todos')).toBeInTheDocument();
  });

  test('loads and displays todos on mount', async () => {
    axios.get.mockResolvedValue({ data: mockTodos });
    await act(async () => {
      render(<App />);
    });

    await waitFor(() => {
      expect(screen.getByText('Learn React')).toBeInTheDocument();
      expect(screen.getByText('Build API')).toBeInTheDocument();
    });
  });

  test('shows loading state initially', () => {
    axios.get.mockImplementation(() => new Promise(() => {})); // Never resolves
    render(<App />);
    expect(screen.getByText('Loading...')).toBeInTheDocument();
  });

  test('shows error message when API fails', async () => {
    axios.get.mockRejectedValue(new Error('Network error'));
    await act(async () => {
      render(<App />);
    });

    await waitFor(() => {
      expect(screen.getByText('Network error')).toBeInTheDocument();
    });
  });

  test('adds a new todo', async () => {
    const user = userEvent.setup();
    axios.get.mockResolvedValueOnce({ data: [] });
    axios.post.mockResolvedValue({ data: { id: 3, title: 'New Todo', completed: false } });
    axios.get.mockResolvedValueOnce({ data: [{ id: 3, title: 'New Todo', completed: false }] });

    await act(async () => {
      render(<App />);
    });

    const input = screen.getByPlaceholderText('Add todo...');
    const button = screen.getByText('Add');

    await user.type(input, 'New Todo');
    await user.click(button);

    await waitFor(() => {
      expect(screen.getByText('New Todo')).toBeInTheDocument();
    });

    expect(axios.post).toHaveBeenCalledWith('/api/todos', { title: 'New Todo' });
  });

  test('toggles todo completion', async () => {
    const user = userEvent.setup();
    axios.get.mockResolvedValueOnce({ data: mockTodos });
    axios.put.mockResolvedValue({ data: { ...mockTodos[0], completed: true } });
    axios.get.mockResolvedValueOnce({ data: [{ ...mockTodos[0], completed: true }, mockTodos[1]] });

    await act(async () => {
      render(<App />);
    });

    await waitFor(() => {
      expect(screen.getByText('Learn React')).toBeInTheDocument();
    });

    const todoText = screen.getByText('Learn React');
    await user.click(todoText);

    expect(axios.put).toHaveBeenCalledWith('/api/todos/1', { completed: true });
  });

  test('deletes a todo', async () => {
    const user = userEvent.setup();
    axios.get.mockResolvedValueOnce({ data: mockTodos });
    axios.delete.mockResolvedValue({});
    axios.get.mockResolvedValueOnce({ data: [mockTodos[1]] });

    await act(async () => {
      render(<App />);
    });

    await waitFor(() => {
      expect(screen.getByText('Learn React')).toBeInTheDocument();
    });

    const deleteButton = screen.getAllByText('Delete')[0];
    await user.click(deleteButton);

    await waitFor(() => {
      expect(screen.queryByText('Learn React')).not.toBeInTheDocument();
    });

    expect(axios.delete).toHaveBeenCalledWith('/api/todos/1');
  });

  test('does not add empty todo', async () => {
    const user = userEvent.setup();
    axios.get.mockResolvedValue({ data: [] });

    await act(async () => {
      render(<App />);
    });

    const button = screen.getByText('Add');
    await user.click(button);

    expect(axios.post).not.toHaveBeenCalled();
  });
});