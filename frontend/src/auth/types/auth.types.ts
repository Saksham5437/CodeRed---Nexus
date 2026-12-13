import { z } from 'zod';
import type { AuthUser, UserRole } from '@/types/auth';

export interface BackendUserDto {
  readonly id: string;
  readonly full_name: string;
  readonly email: string;
  readonly role: UserRole;
  readonly is_active: boolean;
  readonly is_verified: boolean;
  readonly created_at: string;
  readonly last_login_at: string | null;
}

export interface AuthSessionDto {
  readonly access_token: string;
  readonly token_type: string;
  readonly expires_in: number;
  readonly user: BackendUserDto;
}

export interface RegisterResponseDto {
  readonly message: string;
  readonly email: string;
  readonly verification_required: boolean;
  readonly email_dispatched: boolean;
}

export interface MessageResponseDto {
  readonly message: string;
  readonly email_dispatched?: boolean | null;
}

export function mapBackendUser(dto: BackendUserDto): AuthUser {
  return {
    id: dto.id,
    fullName: dto.full_name,
    email: dto.email,
    role: dto.role,
    isActive: dto.is_active,
    isVerified: dto.is_verified,
  };
}

export const passwordPolicySchema = z
  .string()
  .min(10, 'Password must be at least 10 characters.')
  .regex(/[A-Z]/, 'Password must include at least one uppercase letter.')
  .regex(/[a-z]/, 'Password must include at least one lowercase letter.')
  .regex(/\d/, 'Password must include at least one number.')
  .regex(/[^A-Za-z0-9]/, 'Password must include at least one special character.');

export const loginSchema = z.object({
  email: z.string().trim().email('Enter a valid email address.'),
  password: z.string().min(1, 'Password is required.'),
  rememberMe: z.boolean(),
});

export type LoginFormValues = z.infer<typeof loginSchema>;

export const registerSchema = z
  .object({
    fullName: z.string().trim().min(2, 'Full name must be at least 2 characters.').max(120),
    email: z.string().trim().email('Enter a valid work email address.'),
    password: passwordPolicySchema,
    confirmPassword: z.string().min(1, 'Confirm your password.'),
    acceptTerms: z.boolean().refine((val) => val, {
      message: 'You must accept the terms and conditions.',
    }),
  })
  .refine((data) => data.password === data.confirmPassword, {
    message: 'Passwords do not match.',
    path: ['confirmPassword'],
  });

export type RegisterFormValues = z.infer<typeof registerSchema>;

export const forgotPasswordSchema = z.object({
  email: z.string().trim().email('Enter a valid email address.'),
});

export type ForgotPasswordFormValues = z.infer<typeof forgotPasswordSchema>;

export const resetPasswordSchema = z
  .object({
    newPassword: passwordPolicySchema,
    confirmPassword: z.string().min(1, 'Confirm your new password.'),
  })
  .refine((data) => data.newPassword === data.confirmPassword, {
    message: 'Passwords do not match.',
    path: ['confirmPassword'],
  });

export type ResetPasswordFormValues = z.infer<typeof resetPasswordSchema>;

export const resendVerificationSchema = z.object({
  email: z.string().trim().email('Enter a valid email address.'),
});

export type ResendVerificationFormValues = z.infer<typeof resendVerificationSchema>;
