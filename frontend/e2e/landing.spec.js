import { test, expect } from '@playwright/test'

test('landing page presents the primary product actions', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByRole('heading', { name: /Your documents/i })).toBeVisible()
  await expect(page.getByRole('button', { name: 'Start for free' })).toBeVisible()
  await expect(page.getByRole('button', { name: 'Sign in' })).toBeVisible()
})

test('registration action navigates to account creation', async ({ page }) => {
  await page.goto('/')
  await page.getByRole('button', { name: 'Get started' }).click()
  await expect(page).toHaveURL(/\/register$/)
  await expect(page.getByRole('heading', { name: 'Create your workspace' })).toBeVisible()
})

test('login action exposes email and password fields', async ({ page }) => {
  await page.goto('/login')
  await expect(page.getByRole('heading', { name: 'Welcome back' })).toBeVisible()
  await expect(page.getByLabel('Email')).toBeVisible()
  await expect(page.getByLabel('Password')).toBeVisible()
})

test('landing page adapts to a mobile viewport', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto('/')
  await expect(page.getByRole('heading', { name: /Your documents/i })).toBeVisible()
  await expect(page.getByRole('button', { name: 'Get started' })).toBeVisible()
})
