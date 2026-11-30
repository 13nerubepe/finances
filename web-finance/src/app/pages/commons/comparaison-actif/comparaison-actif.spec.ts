import { ComponentFixture, TestBed } from '@angular/core/testing';

import { ComparaisonActifComponent } from './comparaison-actif';

describe('ComparaisonActifComponent', () => {
    let component: ComparaisonActifComponent;
    let fixture: ComponentFixture<ComparaisonActifComponent>;

    beforeEach(async () => {
        await TestBed.configureTestingModule({
            imports: [ComparaisonActifComponent]
        }).compileComponents();

        fixture = TestBed.createComponent(ComparaisonActifComponent);
        component = fixture.componentInstance;
        await fixture.whenStable();
    });

    it('should create', () => {
        expect(component).toBeTruthy();
    });
});
