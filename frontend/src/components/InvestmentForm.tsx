import { useState } from 'react';
import type {
  InvestmentInputs,
  RentalUnit,
  ExpenseItem,
} from '../types/investment';
import {
  createDefaultRentalUnit,
  createDefaultExpense,
} from '../types/investment';
import './InvestmentForm.css';

const apiUrl = import.meta.env.VITE_API_URL;

interface InvestmentFormProps {
  isEmbedded?: boolean;
}

const InvestmentForm = ({ isEmbedded = false }: InvestmentFormProps) => {
  const toDisplayNumber = (value: number) => (Number.isNaN(value) ? '' : value);
  const toDisplayPercent = (value: number) => (Number.isNaN(value) ? '' : value * 100);
  const parseNumberInput = (raw: string, transform?: (n: number) => number): number => {
    if (raw.trim() === '') return Number.NaN;
    const parsed = Number(raw);
    return transform ? transform(parsed) : parsed;
  };
  const safeNumber = (value: number) => (Number.isFinite(value) ? value : 0);

  const getExpenseDollarAmount = (expense: ExpenseItem, purchasePrice: number): number => {
    if (expense.expense_type === 'percent') {
      return (safeNumber(expense.amount) / 100) * safeNumber(purchasePrice);
    }
    return safeNumber(expense.amount);
  };

  const [inputs, setInputs] = useState<InvestmentInputs>({
    purchase_price: Number.NaN,
    down_payment_rate: 0.2,
    annual_interest_rate: 0.045,
    amortization_years: 25,
    rental_units: [createDefaultRentalUnit(1)],
    expenses: [
      createDefaultExpense('Repairs/Maintenance', 'Estimated maintenance and repair costs based on 1% of purchase price', 1, 'percent'),
      createDefaultExpense('Property Tax'),
      createDefaultExpense('Insurance'),
      createDefaultExpense('Gas'),
      createDefaultExpense('Hydro'),
    ],
    renovation_costs: Number.NaN,
  });
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleInputChange = (field: keyof InvestmentInputs, value: number) => {
    setInputs((prev) => ({ ...prev, [field]: value }));
  };

  const handleRentalUnitChange = (id: string, field: keyof RentalUnit, value: string | number) => {
    setInputs((prev) => ({
      ...prev,
      rental_units: prev.rental_units.map((unit) =>
        unit.id === id ? { ...unit, [field]: value } : unit
      ),
    }));
  };

  const addRentalUnit = () => {
    setInputs((prev) => ({
      ...prev,
      rental_units: [...prev.rental_units, createDefaultRentalUnit(prev.rental_units.length + 1)],
    }));
  };

  const removeRentalUnit = (id: string) => {
    setInputs((prev) => ({
      ...prev,
      rental_units: prev.rental_units.filter((unit) => unit.id !== id),
    }));
  };

  const handleExpenseChange = (id: string, field: keyof ExpenseItem, value: string | number) => {
    setInputs((prev) => ({
      ...prev,
      expenses: prev.expenses.map((expense) =>
        expense.id === id ? { ...expense, [field]: value } : expense
      ),
    }));
  };

  const toggleExpenseType = (id: string) => {
    setInputs((prev) => ({
      ...prev,
      expenses: prev.expenses.map((expense) => {
        if (expense.id !== id) return expense;

        const purchasePrice = safeNumber(prev.purchase_price);
        const currentAmount = safeNumber(expense.amount);

        if (expense.expense_type === 'dollar') {
          // Converting from $ to % (rounded to 2 decimal places)
          const percentValue = purchasePrice > 0 ? parseFloat(((currentAmount / purchasePrice) * 100).toFixed(2)) : 0;
          return { ...expense, amount: percentValue, expense_type: 'percent' };
        } else {
          // Converting from % to $ (rounded to 2 decimal places)
          const dollarValue = parseFloat(((currentAmount / 100) * purchasePrice).toFixed(2));
          return { ...expense, amount: dollarValue, expense_type: 'dollar' };
        }
      }),
    }));
  };

  const addExpense = () => {
    setInputs((prev) => ({
      ...prev,
      expenses: [...prev.expenses, createDefaultExpense()],
    }));
  };

  const removeExpense = (id: string) => {
    setInputs((prev) => {
      const updatedExpenses = prev.expenses.filter((expense) => expense.id !== id);
      return {
        ...prev,
        expenses: updatedExpenses,
      };
    });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);

    // Guard against incomplete numeric fields by treating NaN as 0
    const purchasePrice = safeNumber(inputs.purchase_price);
    const downPaymentRate = safeNumber(inputs.down_payment_rate);
    const annualInterestRate = safeNumber(inputs.annual_interest_rate);
    const amortizationYears = safeNumber(inputs.amortization_years);
    const renovationCosts = safeNumber(inputs.renovation_costs);

    // Transform data to match backend format
    const payload = {
      purchase_price: purchasePrice,
      down_payment_rate: downPaymentRate,
      annual_interest_rate: annualInterestRate,
      amortization_years: amortizationYears,
      rental_units: inputs.rental_units.map((unit, idx) => ({
        name: unit.name || `Unit ${idx + 1}`,
        monthly_rent: safeNumber(unit.monthly_rent),
        vacancy_rate: safeNumber(unit.vacancy_rate),
        months_occupied: safeNumber(unit.months_occupied),
      })),
      expenses: inputs.expenses
        .filter((exp) => exp.name.trim().length > 0)
        .map((exp) => ({
          name: exp.name,
          amount: getExpenseDollarAmount(exp, purchasePrice)
        })),
      renovation_costs: renovationCosts,
    };

    try {
      const response = await fetch(`${apiUrl}/api/report`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });

      if (!response.ok) {
        throw new Error(`Failed to generate report (${response.status})`);
      }

      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'investment_report.xlsx';
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Report generation failed:', error);
      alert('Could not generate report. Please try again.');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className={isEmbedded ? undefined : 'investment-form-container'}>
      <form onSubmit={handleSubmit} className="investment-form">
        <div className="form-header">
          <h1>Cash Flow Calculator</h1>
          <p>Enter your property details to generate a comprehensive investor spreadsheet</p>
        </div>
        {/* Investment Section */}
        <section className="form-section">
          <h2>Property Investment</h2>
          <div className="form-grid">
            <div className="form-group">
              <label htmlFor="purchase_price">Purchase Price</label>
              <div className="input-wrapper">
                <span className="input-prefix">$</span>
                <input
                  type="number"
                  id="purchase_price"
                  value={toDisplayNumber(inputs.purchase_price)}
                  onChange={(e) => handleInputChange('purchase_price', parseNumberInput(e.target.value))}
                  onWheel={(e) => e.currentTarget.blur()}
                  placeholder="0"
                  required
                />
              </div>
            </div>

            <div className="form-group">
              <label htmlFor="down_payment_rate">Down Payment</label>
              <div className="input-wrapper">
                <input
                  type="number"
                  id="down_payment_rate"
                  value={toDisplayPercent(inputs.down_payment_rate)}
                  onChange={(e) => handleInputChange('down_payment_rate', parseNumberInput(e.target.value, (n) => n / 100))}
                  onWheel={(e) => e.currentTarget.blur()}
                  placeholder="0"
                  min="0"
                  max="100"
                  step="0.1"
                  required
                />
                <span className="input-suffix">%</span>
              </div>
              <small className="form-hint">
                ${(safeNumber(inputs.purchase_price * inputs.down_payment_rate) || 0).toLocaleString(undefined, { maximumFractionDigits: 0 })}
              </small>
            </div>

            <div className="form-group">
              <label htmlFor="renovation_costs">Estimated Renovation Costs</label>
              <div className="input-wrapper">
                <span className="input-prefix">$</span>
                <input
                  type="number"
                  id="renovation_costs"
                  value={toDisplayNumber(inputs.renovation_costs)}
                  onChange={(e) => handleInputChange('renovation_costs', parseNumberInput(e.target.value))}
                  onWheel={(e) => e.currentTarget.blur()}
                  placeholder="0"
                  min="0"
                />
              </div>
            </div>
          </div>
          <p style={{ fontSize: '0.9rem', color: '#666', marginTop: '0.75rem', fontStyle: 'italic' }}>
            *To find out how to estimate additional closing costs, check out my{' '}
            <a 
              href="https://brentdietrich.initiarealestate.com" 
              target="_blank" 
              rel="noopener noreferrer"
              style={{ color: '#FED00A', textDecoration: 'underline' }}
            >
              Closing Costs Guide (Coming Soon!)
            </a>.
          </p>
        </section>

        {/* Mortgage Section */}
        <section className="form-section">
          <h2>Mortgage Details</h2>
          <div className="form-grid">
            <div className="form-group">
              <label htmlFor="annual_interest_rate">Interest Rate</label>
              <div className="input-wrapper">
                <input
                  type="number"
                  id="annual_interest_rate"
                  value={toDisplayPercent(inputs.annual_interest_rate)}
                  onChange={(e) => handleInputChange('annual_interest_rate', parseNumberInput(e.target.value, (n) => n / 100))}
                  onWheel={(e) => e.currentTarget.blur()}
                  placeholder="0"
                  min="0"
                  max="100"
                  step="0.01"
                  required
                />
                <span className="input-suffix">%</span>
              </div>
            </div>

            <div className="form-group">
              <label htmlFor="amortization_years">Amortization Period</label>
              <div className="input-wrapper">
                <input
                  type="number"
                  id="amortization_years"
                  value={toDisplayNumber(inputs.amortization_years)}
                  onChange={(e) => handleInputChange('amortization_years', parseNumberInput(e.target.value))}
                  onWheel={(e) => e.currentTarget.blur()}
                  placeholder="0"
                  min="1"
                  max="50"
                  required
                />
                <span className="input-suffix">years</span>
              </div>
            </div>

            <div className="form-group">
              <label>Loan Amount</label>
              <div className="calculated-value">
                ${(safeNumber(inputs.purchase_price) * (1 - safeNumber(inputs.down_payment_rate)) || 0).toLocaleString(undefined, { maximumFractionDigits: 0 })}
              </div>
            </div>
          </div>
        </section>

        {/* Rental Income Section */}
        <section className="form-section">
          <div className="section-header">
            <h2>Rental Income</h2>
            <button type="button" onClick={addRentalUnit} className="add-button">
              <span className="plus-icon">+</span> Add Unit
            </button>
          </div>

          <div className="dynamic-list">
            {inputs.rental_units.map((unit, index) => (
              <div key={unit.id} className="dynamic-item">
                <div className="item-header">
                  <input
                    type="text"
                    value={unit.name}
                    onChange={(e) => handleRentalUnitChange(unit.id, 'name', e.target.value)}
                    className="item-name-input"
                    placeholder={`Unit ${index + 1}`}
                  />
                  {inputs.rental_units.length > 1 && (
                    <button
                      type="button"
                      onClick={() => removeRentalUnit(unit.id)}
                      className="remove-button"
                      aria-label="Remove unit"
                    >
                      ×
                    </button>
                  )}
                </div>

                <div className="form-grid">
                  <div className="form-group">
                    <label>Monthly Rent</label>
                    <div className="input-wrapper">
                      <span className="input-prefix">$</span>
                      <input
                        type="number"
                        value={toDisplayNumber(unit.monthly_rent)}
                        onChange={(e) => handleRentalUnitChange(unit.id, 'monthly_rent', parseNumberInput(e.target.value))}
                        onWheel={(e) => e.currentTarget.blur()}
                        placeholder="0"
                        required
                      />
                    </div>
                  </div>

                  <div className="form-group">
                    <label>
                      Vacancy Rate
                      <span className="info-icon" title="Percentage of time the unit is expected to be vacant between tenants">
                        <svg width="16" height="16" viewBox="0 0 16 16" fill="none" xmlns="http://www.w3.org/2000/svg">
                          <circle cx="8" cy="8" r="7" stroke="currentColor" strokeWidth="1.5" fill="none" />
                          <path d="M8 7V11" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" />
                          <circle cx="8" cy="5" r="0.75" fill="currentColor" />
                        </svg>
                      </span>
                    </label>
                    <div className="input-wrapper">
                      <input
                        type="number"
                        value={toDisplayPercent(unit.vacancy_rate)}
                        onChange={(e) => handleRentalUnitChange(unit.id, 'vacancy_rate', parseNumberInput(e.target.value, (n) => n / 100))}
                        onWheel={(e) => e.currentTarget.blur()}
                        placeholder="0"
                        min="0"
                        max="100"
                        step="0.1"
                        required
                      />
                      <span className="input-suffix">%</span>
                    </div>
                  </div>

                  <div className="form-group">
                    <label>
                      Months Occupied
                      <span className="info-icon" title="Months per year the property is intentionally rented (seasonal or planned use)">
                        <svg width="16" height="16" viewBox="0 0 16 16" fill="none" xmlns="http://www.w3.org/2000/svg">
                          <circle cx="8" cy="8" r="7" stroke="currentColor" strokeWidth="1.5" fill="none" />
                          <path d="M8 7V11" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" />
                          <circle cx="8" cy="5" r="0.75" fill="currentColor" />
                        </svg>
                      </span>
                    </label>
                    <div className="input-wrapper">
                      <input
                        type="number"
                        value={toDisplayNumber(unit.months_occupied)}
                        onChange={(e) => handleRentalUnitChange(unit.id, 'months_occupied', parseNumberInput(e.target.value))}
                        onWheel={(e) => e.currentTarget.blur()}
                        placeholder="0"
                        min="1"
                        max="12"
                        required
                      />
                      <span className="input-suffix">months</span>
                    </div>
                  </div>
                </div>

                <div className="annual-income">
                  Annual Income: ${(safeNumber(unit.monthly_rent) * (1 - safeNumber(unit.vacancy_rate)) * safeNumber(unit.months_occupied)).toLocaleString(undefined, { maximumFractionDigits: 0 })}
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* Expenses Section */}
        <section className="form-section">
          <div className="section-header">
            <h2>Annual Expenses</h2>
            <button type="button" onClick={addExpense} className="add-button">
              <span className="plus-icon">+</span> Add Expense
            </button>
          </div>

          <div className="dynamic-list">
            {inputs.expenses.map((expense) => (
              <div key={expense.id} className="dynamic-item compact">
                <div className="expense-row">
                  <div className="expense-name-wrapper">
                    <input
                      type="text"
                      value={expense.name}
                      onChange={(e) => handleExpenseChange(expense.id, 'name', e.target.value)}
                      className="expense-name-input"
                      placeholder="Expense name"
                      required
                    />
                    {expense.description && (
                      <span className="info-icon" title={expense.description}>
                        <svg width="16" height="16" viewBox="0 0 16 16" fill="none" xmlns="http://www.w3.org/2000/svg">
                          <circle cx="8" cy="8" r="7" stroke="currentColor" strokeWidth="1.5" fill="none" />
                          <path d="M8 7V11" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" />
                          <circle cx="8" cy="5" r="0.75" fill="currentColor" />
                        </svg>
                      </span>
                    )}
                  </div>
                  <div className="expense-input-group">
                    <div className="input-wrapper">
                      {expense.expense_type === 'dollar' && <span className="input-prefix">$</span>}
                      <input
                        type="number"
                        value={toDisplayNumber(expense.amount)}
                        onChange={(e) => handleExpenseChange(expense.id, 'amount', parseNumberInput(e.target.value))}
                        onWheel={(e) => e.currentTarget.blur()}
                        placeholder="0"
                        required
                      />
                      {expense.expense_type === 'percent' && <span className="input-suffix">%</span>}
                    </div>
                    <div className="toggle-switch">
                      <button
                        type="button"
                        onClick={() => expense.expense_type === 'percent' && toggleExpenseType(expense.id)}
                        className={`toggle-option ${expense.expense_type === 'dollar' ? 'active' : ''}`}
                        aria-label="Dollar amount"
                        title="Enter the exact dollar amount if known"
                      >
                        $
                      </button>
                      <button
                        type="button"
                        onClick={() => expense.expense_type === 'dollar' && toggleExpenseType(expense.id)}
                        className={`toggle-option ${expense.expense_type === 'percent' ? 'active' : ''}`}
                        aria-label="Percentage"
                        title="Enter as a percentage of the property purchase price"
                      >
                        %
                      </button>
                    </div>
                  </div>
                  <button
                    type="button"
                    onClick={() => removeExpense(expense.id)}
                    className="remove-button"
                    aria-label="Remove expense"
                  >
                    ×
                  </button>
                </div>
              </div>
            ))}
            <div className="total-row">
              <span>Total Annual Expenses:</span>
              <strong>${inputs.expenses.reduce((sum, exp) => sum + getExpenseDollarAmount(exp, inputs.purchase_price), 0).toLocaleString(undefined, { maximumFractionDigits: 0 })}</strong>
            </div>
          </div>
        </section>

        {/* Submit Button */}
        <div className="form-actions">
          <button type="submit" className="submit-button" disabled={isSubmitting}>
            {isSubmitting ? 'Generating...' : 'Generate Investor Spreadsheet'}
          </button>
        </div>
      </form>
    </div>
  );
};

export default InvestmentForm;
