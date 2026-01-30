// Types for investment inputs
export interface RentalUnit {
  id: string;
  name: string;
  monthly_rent: number;
  vacancy_rate: number;
  months_occupied: number;
}

export interface ExpenseItem {
  id: string;
  name: string;
  amount: number;
  expense_type: 'dollar' | 'percent';
  description?: string;
}

export interface InvestmentInputs {
  // Property
  purchase_price: number;
  down_payment_rate: number;

  // Mortgage
  annual_interest_rate: number;
  amortization_years: number;

  // Rental income
  rental_units: RentalUnit[];

  // Expenses
  expenses: ExpenseItem[];

  // Renovations
  renovation_costs: number;
}

export const createDefaultRentalUnit = (index: number): RentalUnit => ({
  id: crypto.randomUUID(),
  name: `Unit ${index}`,
  monthly_rent: Number.NaN,
  vacancy_rate: 0.05,
  months_occupied: 12,
});

export const createDefaultExpense = (name: string = '', description?: string, amount: number = Number.NaN, expense_type: 'dollar' | 'percent' = 'dollar'): ExpenseItem => ({
  id: crypto.randomUUID(),
  name,
  amount,
  expense_type,
  description,
});
