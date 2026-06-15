import { Component, type ErrorInfo, type ReactNode } from 'react';

import { Button, Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui';

interface Props {
  children: ReactNode;
}

interface State {
  hasError: boolean;
  error?: Error;
}

export class ErrorBoundary extends Component<Props, State> {
  state: State = { hasError: false };

  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error };
  }

  componentDidCatch(error: Error, info: ErrorInfo): void {
    console.error('Unhandled app error', error, info);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="flex min-h-screen items-center justify-center bg-background p-6">
          <Card className="w-full max-w-xl">
            <CardHeader>
              <CardTitle>Something went wrong</CardTitle>
              <CardDescription>The compliance dashboard hit an unexpected error.</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <p className="text-sm text-muted-foreground">{this.state.error?.message ?? 'Unknown error'}</p>
              <Button onClick={() => window.location.reload()}>Reload app</Button>
            </CardContent>
          </Card>
        </div>
      );
    }

    return this.props.children;
  }
}
