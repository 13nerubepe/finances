import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting } from '@angular/common/http/testing';

import { PortofolioDistribution } from './portofolio-distribution';

describe('PortofolioDistribution', () => {
    let component: PortofolioDistribution;
    let fixture: ComponentFixture<PortofolioDistribution>;

    beforeEach(async () => {
        await TestBed.configureTestingModule({
            imports: [PortofolioDistribution],
            providers: [provideHttpClient(), provideHttpClientTesting()]
        }).compileComponents();

        fixture = TestBed.createComponent(PortofolioDistribution);
        component = fixture.componentInstance;
        await fixture.whenStable();
    });

    it('should create', () => {
        expect(component).toBeTruthy();
    });
});
